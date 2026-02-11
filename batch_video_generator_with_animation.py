import os
import json
import subprocess
import re
from pathlib import Path
from datetime import datetime
import sys
import io

# Force stdout to use UTF-8
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')


BASE_DIR = Path(__file__).resolve().parent
os.chdir(BASE_DIR)


class VideoGenerator:
    def __init__(self, content_file="content.txt", base_dir=None, ffmpeg_path=None):
        """Initialize the video generator with tracking system"""
        self.base_dir = Path(base_dir) if base_dir else Path.cwd()
        self.state_file = self.base_dir / "video_generation_state.json"
        self.content_file = self.base_dir / content_file
        self.state = self.load_state()
        self.content_dict = {}  # Will store parsed content
        self.custom_ffmpeg_path = ffmpeg_path
        
        # Define stock and output folders
        self.stock_folder = self.base_dir / "stock"
        self.output_folder = self.base_dir / "output"
        
        # Create folders if they don't exist
        self.stock_folder.mkdir(exist_ok=True)
        self.output_folder.mkdir(exist_ok=True)
        
        # Video settings for vertical format (720x1280)
        self.video_width = 720
        self.video_height = 1280
        self.font_name = "Noto Sans Tamil"  # Font family name (not filename)
        
        # Text styling - OPTIMIZED for 9:16 vertical video (Instagram/TikTok/Shorts)
        self.base_font_size = 56  # Starting point
        self.margin_h = 50  # Horizontal margin (left/right padding)
        self.margin_v = 200  # Vertical margin (more space top/bottom for better positioning)
        
        # Load content from content.txt
        self._load_content_file()
        
        # Verify FFmpeg
        self._check_ffmpeg()
        
    def _load_content_file(self):
        """Load and parse content.txt file"""
        if not self.content_file.exists():
            print(f"  Content file not found: {self.content_file}")
            return
        
        try:
            with open(self.content_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            # Split content by number pattern (1., 2., 3., etc.)
            import re
            # Split by pattern like "1.", "2.", etc. (with or without newline before)
            parts = re.split(r'(?:^|\n)(\d+)\.', content)
            
            # parts[0] is empty or text before first number
            # parts[1] = "1", parts[2] = content for 1
            # parts[3] = "2", parts[4] = content for 2, etc.
            
            for i in range(1, len(parts), 2):
                if i + 1 < len(parts):
                    number = int(parts[i])
                    text_content = parts[i + 1].strip()
                    if text_content:  # Only add non-empty content
                        self.content_dict[number] = text_content
            
            print(f" Loaded {len(self.content_dict)} content items from {self.content_file.name}")
            if self.content_dict:
                print(f"   Content numbers: {sorted(self.content_dict.keys())}")
            
        except Exception as e:
            print(f" Error loading content file: {e}")
    
    def _check_ffmpeg(self):
        """Check if FFmpeg is available"""
        ffmpeg = self._find_ffmpeg()
        if ffmpeg:
            print(f" FFmpeg found: {ffmpeg}")
        else:
            print(f"\n FFmpeg not found!")
            print(f"\n Please install FFmpeg:")
            print(f"   1. Download from: https://www.gyan.dev/ffmpeg/builds/")
            print(f"   2. Extract to C:\\ffmpeg")
            print(f"   3. Add C:\\ffmpeg\\bin to system PATH")
            print(f"   OR")
            print(f"   Use: choco install ffmpeg (if you have Chocolatey)")
            print(f"\n Or specify custom path when creating VideoGenerator:")
            print(f"   generator = VideoGenerator(ffmpeg_path='C:\\path\\to\\ffmpeg.exe')")
            raise FileNotFoundError("FFmpeg is required but not found")
    
    def load_state(self):
        """Load the state file to track used resources"""
        if self.state_file.exists():
            with open(self.state_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        else:
            return {
                "used_videos": [],
                "processed_texts": {},  # text_number: {"video": "filename", "output": "filename"}
                "last_processed": 0,
                "history": []
            }
    
    def save_state(self):
        """Save the current state"""
        with open(self.state_file, 'w', encoding='utf-8') as f:
            json.dump(self.state, indent=2, fp=f, ensure_ascii=False)
        print(f" State saved to {self.state_file}")
    
    def reset_state(self):
        """Reset the tracking state"""
        self.state = {
            "used_videos": [],
            "processed_texts": {},
            "last_processed": 0,
            "history": []
        }
        self.save_state()
        print(" State reset successfully!")
    
    def get_available_videos(self):
        """Get list of available stock videos from stock folder"""
        all_videos = list(self.stock_folder.glob("*.mp4"))
        
        if not all_videos:
            print(f"  No stock videos found in: {self.stock_folder}")
            print(f"   Please add .mp4 files to the stock folder")
            return []
        
        # Return unused videos first, then used ones if we run out
        unused = [v for v in all_videos if v.name not in self.state["used_videos"]]
        if unused:
            return unused
        else:
            print("  All videos have been used. Reusing from the beginning...")
            return all_videos
    
    def calculate_optimal_font_size(self, text, video_width, video_height):
        """Calculate optimal font size for 9:16 vertical video with Tamil text"""
        lines = text.split('\n')
        num_lines = len(lines)
        
        # Find the longest line in characters
        longest_line = max(len(line) for line in lines) if lines else 0
        
        # Available space for text
        available_width = video_width - (2 * self.margin_h)  # 620px with margin_h=50
        available_height = video_height - (2 * self.margin_v)  # 880px with margin_v=200
        
        # For NotoSansTamil_Condensed-Regular font:
        # Tamil characters with diacritics need approximately 0.7x font_size in width
        # This is more accurate for condensed Tamil fonts
        tamil_char_width = 0.7
        
        # Calculate font size based on WIDTH (longest line must fit)
        font_from_width = available_width / (longest_line * tamil_char_width)
        
        # Calculate font size based on HEIGHT (all lines must fit vertically)
        # Line height with spacing: 1.5x font size (standard for readability)
        line_height_ratio = 1.5
        font_from_height = available_height / (num_lines * line_height_ratio)
        
        # Use the SMALLER value to ensure text fits in both dimensions
        calculated_font = min(font_from_width, font_from_height)
        
        # For 9:16 vertical social media videos:
        # Minimum: 40px (still readable on mobile)
        # Maximum: 70px (doesn't dominate the screen)
        font_size = int(min(max(calculated_font, 40), 70))
        
        return font_size
    
    def create_ass_subtitle(self, text_content, ass_file, video_duration):
        """Create ASS subtitle file with cumulative line-by-line animation"""
        font_size = self.calculate_optimal_font_size(
            text_content, self.video_width, self.video_height
        )

        text_content = text_content.strip()
        lines = text_content.split('\n')
        lines = [line.strip() for line in lines if line.strip()]  # Remove empty lines

        if not lines:
            return None

        num_lines = len(lines)
        time_per_line = video_duration / num_lines

        ass_content = f"""[Script Info]
Title: Tamil Text Video
ScriptType: v4.00+
PlayResX: {self.video_width}
PlayResY: {self.video_height}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,{self.font_name},{font_size},&H00000000,&H00000000,&H00FFFFFF,&H00FFFFFF,0,0,0,0,100,100,0,0,3,12,0,5,{self.margin_h},{self.margin_h},{self.margin_v},1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""

        # Create cumulative dialogue entries - text builds up progressively
        for i in range(num_lines):
            start_time = i * time_per_line
            end_time = video_duration  # Each cumulative block stays until the end

            start_formatted = self._format_time(start_time)
            end_formatted = self._format_time(end_time)

            # Build the cumulative text (all lines up to current)
            cumulative_text = '\\N'.join(lines[:i+1])

            # Only animate the newly added line
            if i == 0:
                # First line gets full animation
                animation_tags = r"{\fscx90\fscy90\t(0,140,\fscx100\fscy100)}"
                display_text = f"{animation_tags}{lines[0]}"
            else:
                # Subsequent additions: previous lines normal, new line animated
                prev_lines = '\\N'.join(lines[:i])
                new_line_animation = r"{\fscx90\fscy90\t(0,140,\fscx100\fscy100)}"
                display_text = f"{prev_lines}\\N{new_line_animation}{lines[i]}"

            ass_content += f"Dialogue: 0,{start_formatted},{end_formatted},Default,,0,0,0,,{display_text}\n"

        with open(ass_file, "w", encoding="utf-8") as f:
            f.write(ass_content)

        print(f" Created subtitle file: {ass_file.name}")
        print(f"Animation: Progressive text buildup ({num_lines} lines, {time_per_line:.1f}s intervals)")
        print(f" Preview: {text_content[:80]}...")

        return ass_file    
    def _format_time(self, seconds):
        """Format seconds to ASS time format (H:MM:SS.cs)"""
        hours = int(seconds // 3600)
        minutes = int((seconds % 3600) // 60)
        secs = seconds % 60
        return f"{hours}:{minutes:02d}:{secs:05.2f}"
    
    def get_video_duration(self, video_path):
        """Get video duration using ffprobe"""
        try:
            cmd = [
                'ffprobe',
                '-v', 'error',
                '-show_entries', 'format=duration',
                '-of', 'default=noprint_wrappers=1:nokey=1',
                str(video_path)
            ]
            result = subprocess.run(
                cmd, 
                capture_output=True, 
                text=True,
                creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0
            )
            if result.returncode == 0 and result.stdout.strip():
                duration = float(result.stdout.strip())
                return min(duration, 10)  # Cap at 15 seconds
            else:
                print(f"  Could not get video duration, using 10s")
                return 10.0
        except FileNotFoundError:
            print(f"  ffprobe not found. Using default 10s duration")
            print(f"   Install FFmpeg or add it to PATH")
            return 10.0
        except Exception as e:
            print(f"  Could not get video duration, using 10s: {e}")
            return 10.0
    
    def process_single_video(self, text_number, video_file):
        """Process a single video with text overlay"""
        print(f"\n{'='*60}")
        print(f"Processing Video #{text_number}")
        print(f"{'='*60}")
        
        # Get text content from content dictionary
        if text_number not in self.content_dict:
            print(f" Content #{text_number} not found in {self.content_file.name}")
            return None
        
        text_content = self.content_dict[text_number]
        
        if not text_content:
            print(f" Content #{text_number} is empty")
            return None
        
        print(f" Text: {text_content[:50]}...")
        print(f" Video: {video_file.name}")
        
        # Get video duration
        video_duration = self.get_video_duration(video_file)
        print(f" Video duration: {video_duration:.2f}s")
        
        # Create temporary ASS file
        ass_file = self.base_dir / f"temp_{text_number}.ass"
        self.create_ass_subtitle(text_content, ass_file, video_duration)
        
        # Generate output filename in output folder
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_file = self.output_folder / f"output_{text_number}_{timestamp}.mp4"
        
        # Build FFmpeg command
        ffmpeg_cmd = self._build_ffmpeg_command(
            video_file, ass_file, output_file, video_duration
        )
        
        # Execute FFmpeg
        print(f"\n Generating video...")
        try:
            result = subprocess.run(
                ffmpeg_cmd,
                capture_output=True,
                text=True,
                creationflags=subprocess.CREATE_NO_WINDOW if os.name == 'nt' else 0
            )
            
            if result.returncode == 0 and output_file.exists():
                print(f" Video created successfully: {output_file.name}")
                
                # Update state
                self.state["used_videos"].append(video_file.name)
                
                self.state["processed_texts"][str(text_number)] = {
                    "video": video_file.name,
                    "output": output_file.name,
                    "timestamp": timestamp,
                    "text_preview": text_content[:100]
                }
                
                self.state["last_processed"] = text_number
                self.state["history"].append({
                    "text_number": text_number,
                    "timestamp": timestamp,
                    "output": output_file.name
                })
                
                # Clean up temporary ASS file
                if ass_file.exists():
                    ass_file.unlink()
                
                return output_file
            else:
                print(f" FFmpeg error:")
                print(result.stderr)
                return None
                
        except Exception as e:
            print(f" Error during video generation: {e}")
            return None
    
    def _build_ffmpeg_command(self, video_file, ass_file, output_file, duration):
        """Build optimized FFmpeg command"""
        # Check if ffmpeg is available
        ffmpeg_cmd = self._find_ffmpeg()
        if not ffmpeg_cmd:
            raise FileNotFoundError("FFmpeg not found. Please install FFmpeg and add it to PATH")
        
        # Use simple relative path for ASS file (no complex escaping needed)
        ass_path = str(ass_file.name)  # Just the filename, not full path
        
        cmd = [
            ffmpeg_cmd,
            '-y',  # Overwrite output file
            '-i', str(video_file),
            '-vf', (
                f"trim=duration={duration},"
                f"setpts=PTS-STARTPTS,"
                f"scale={self.video_width}:{self.video_height}:force_original_aspect_ratio=increase,"
                f"crop={self.video_width}:{self.video_height},"
                f"ass={ass_path}"
            ),
            '-c:v', 'libx264',
            '-preset', 'medium',
            '-crf', '23',
            '-pix_fmt', 'yuv420p',
            '-an',
            str(output_file)
        ]
        
        return cmd
        
        # Debug: Print FFmpeg command
        print(f"\n FFmpeg command:")
        print(f"   {' '.join(cmd[:5])}")
        print(f"   Video filter: {vf[:100]}...")
        print(f"   Output: {output_file.name}\n")
        
        return cmd
    
    def _find_ffmpeg(self):
        """Find ffmpeg executable in PATH or common locations"""
        import shutil
        
        # Use custom path if provided
        if self.custom_ffmpeg_path:
            if os.path.exists(self.custom_ffmpeg_path):
                return self.custom_ffmpeg_path
            else:
                print(f"  Custom FFmpeg path not found: {self.custom_ffmpeg_path}")
        
        # Try to find in PATH
        ffmpeg_path = shutil.which('ffmpeg')
        if ffmpeg_path:
            return ffmpeg_path
        
        # Try common Windows locations
        if os.name == 'nt':
            common_paths = [
                r"C:\Users\Downloads\ffmpeg-master-latest-win64-gpl-shared\bin\ffmpeg.exe",
                r"C:\ffmpeg\bin\ffmpeg.exe",
                r"C:\Program Files\ffmpeg\bin\ffmpeg.exe",
                r"C:\Program Files (x86)\ffmpeg\bin\ffmpeg.exe",
                os.path.expanduser(r"~\ffmpeg\bin\ffmpeg.exe"),
                os.path.expanduser(r"~\Downloads\ffmpeg-master-latest-win64-gpl-shared\bin\ffmpeg.exe"),
            ]
            for path in common_paths:
                if os.path.exists(path):
                    return path
        
        return None
    
    def batch_process(self, start_number, count):
        """Process multiple videos in batch"""
        print(f"\n{'='*60}")
        print(f" BATCH PROCESSING: Videos {start_number} to {start_number + count - 1}")
        print(f"{'='*60}\n")
        
        # Get available resources
        available_videos = self.get_available_videos()
        
        if not available_videos:
            print(" No stock videos found in the directory!")
            return []
        
        print(f" Available stock videos: {len(available_videos)}")
        
        successful_outputs = []
        
        for i in range(count):
            text_number = start_number + i
            
            # Check if already processed
            if str(text_number) in self.state["processed_texts"]:
                print(f"\n  Video #{text_number} already processed. Skipping...")
                existing = self.state["processed_texts"][str(text_number)]
                print(f"   Previous output: {existing['output']}")
                continue
            
            # Check if content exists for this number
            if text_number not in self.content_dict:
                print(f"\n Content #{text_number} not found in {self.content_file.name} - Skipping...")
                continue
            
            # Select video (rotate through available)
            video_index = i % len(available_videos)
            video_file = available_videos[video_index]
            
            # Process video with text overlay
            output = self.process_single_video(text_number, video_file)
            
            if output:
                successful_outputs.append(output)
                self.save_state()
        
        # Summary
        print(f"\n{'='*60}")
        print(f" BATCH COMPLETE!")
        print(f"{'='*60}")
        print(f" Successfully generated: {len(successful_outputs)} videos")
        for output in successful_outputs:
            print(f"   ✓ {output.name}")
        
        return successful_outputs
    
    def show_status(self):
        """Display current status and history"""
        print(f"\n{'='*60}")
        print(f" VIDEO GENERATOR STATUS")
        print(f"{'='*60}\n")
        
        print(f"Content file: {self.content_file.name}")
        print(f"Available content items: {len(self.content_dict)}")
        if self.content_dict:
            content_numbers = sorted(self.content_dict.keys())
            print(f"Content numbers: {content_numbers[0]}-{content_numbers[-1]}")
        
        print(f"\nLast processed: #{self.state['last_processed']}")
        print(f"Total videos generated: {len(self.state['processed_texts'])}")
        print(f"Used stock videos: {len(self.state['used_videos'])}")
        
        if self.state['processed_texts']:
            print(f"\n Processed videos:")
            for num, data in sorted(self.state['processed_texts'].items(), key=lambda x: int(x[0])):
                print(f"   #{num}: {data['output']}")
                print(f"      Video: {data['video']}")
                print(f"      Text: {data['text_preview'][:50]}...")


def main():
    """Main entry point for the script"""
    import sys
    
    try:
        generator = VideoGenerator()
    except FileNotFoundError as e:
        print(f"\n{e}")
        return
    
    if len(sys.argv) < 2:
        print("""
╔════════════════════════════════════════════════════════════╗
║        Tamil Text Video Generator - Batch Processor        ║
╚════════════════════════════════════════════════════════════╝

Usage:
  python batch_video_generator.py <command> [options]

Commands:
  batch <start> <count>    - Generate batch of videos
                            Example: batch 1 5 (generates videos 1-5)
                            Example: batch 6 5 (generates videos 6-10)
  
  status                   - Show current processing status
  
  reset                    - Reset tracking (allows reusing videos)

Examples:
  python batch_video_generator.py batch 1 5
  python batch_video_generator.py batch 6 5
  python batch_video_generator.py status
  python batch_video_generator.py reset
        """)
        return
    
    command = sys.argv[1].lower()
    
    if command == "batch":
        if len(sys.argv) < 4:
            print(" Usage: batch <start_number> <end_number>")
            return

        def safe_int(arg, name):
            try:
                     return int(str(arg).strip().strip('"').strip("'"))
            except ValueError:
             print(f" {name} must be an integer")
            sys.exit(1)

        start_num = safe_int(sys.argv[2], "Start number")
        end_num   = safe_int(sys.argv[3], "End number")

        if end_num < start_num:
          print(" End number must be greater than or equal to start number")
          return

        count = end_num - start_num + 1
        generator.batch_process(start_num, count)
    
    elif command == "status":
        generator.show_status()
    
    elif  command == "reset":
    # Allow non-interactive reset for automation (n8n)
        
            generator.reset_state()
        
        
    
    else:
        print(f" Unknown command: {command}")
        print("Use: batch, status, or reset")


if __name__ == "__main__":
    main()
