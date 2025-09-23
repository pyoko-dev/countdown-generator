import argparse
from moviepy.video.VideoClip import VideoClip
from PIL import Image, ImageDraw, ImageFont
import numpy as np
import datetime
import os
import re
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, colorchooser


def parse_color_string(color_string):
    """
    Parses a CSS-like color string and returns an RGB tuple.
    Supports #RRGGBB, rgb(R,G,B), and common named colors.
    """
    color_string = color_string.strip().lower()
    named_colors = {
        "red": (255, 0, 0), "green": (0, 128, 0), "blue": (0, 0, 255), "white": (255, 255, 255),
        "black": (0, 0, 0), "yellow": (255, 255, 0), "cyan": (0, 255, 255), "magenta": (255, 0, 255),
        "gray": (128, 128, 128), "grey": (128, 128, 128), "orange": (255, 165, 0), "purple": (128, 0, 128),
        "lime": (0, 255, 0), "teal": (0, 128, 128), "navy": (0, 0, 128), "maroon": (128, 0, 0),
        "olive": (128, 128, 0),
    }
    if color_string in named_colors:
        return named_colors[color_string]
    hex_match = re.match(r"^#?([0-9a-fA-F]{6})$", color_string)
    if hex_match:
        hex_val = hex_match.group(1)
        return (int(hex_val[0:2], 16), int(hex_val[2:4], 16), int(hex_val[4:6], 16))
    rgb_match = re.match(r"^rgb\((\d{1,3}),\s*(\d{1,3}),\s*(\d{1,3})\)$", color_string)
    if rgb_match:
        r, g, b = int(rgb_match.group(1)), int(rgb_match.group(2)), int(rgb_match.group(3))
        if all(0 <= val <= 255 for val in [r, g, b]):
            return (r, g, b)
    raise ValueError(f"Invalid color string format: {color_string}")

def parse_margin_string(margin_string, resolution):
    """
    Parses a margin string (e.g., "20px", "5%") and returns a pixel value.
    """
    width, height = resolution
    margin_string = margin_string.strip().lower()
    if margin_string.endswith('px'):
        try:
            return int(margin_string[:-2])
        except ValueError:
            raise ValueError(f"Invalid pixel margin format: {margin_string}. Expected 'Npx'.")
    elif margin_string.endswith('%'):
        try:
            percentage = float(margin_string[:-1])
            return int(min(width, height) * (percentage / 100.0))
        except ValueError:
            raise ValueError(f"Invalid percentage margin format: {margin_string}. Expected 'N%' or 'Npx'.")
    else:
        raise ValueError(f"Invalid margin format: {margin_string}. Expected 'Npx' or 'N%'.")


def make_frame(t, resolution, total_seconds, background_image_pil=None, top_text=None, counter_position="center", font_color=(255, 255, 255), margin_px=20):
    """
    Generates a video frame for the given time.
    """
    width, height = resolution
    remaining_seconds = total_seconds - int(t)
    td = datetime.timedelta(seconds=remaining_seconds)
    hours = remaining_seconds // 3600
    minutes = (remaining_seconds % 3600) // 60
    seconds = remaining_seconds % 60
    time_str = f"{hours:02}:{minutes:02}:{seconds:02}"

    if background_image_pil:
        img = background_image_pil.copy()
    else:
        img = Image.new('RGB', (width, height), color = 'black')
    d = ImageDraw.Draw(img)

    base_width, base_height = (1080, 1920)
    base_font_size_counter = 150
    base_font_size_top_text = 80
    scale_factor = min(width / base_width, height / base_height)
    font_size_counter = int(base_font_size_counter * scale_factor)
    font_size_top_text = int(base_font_size_top_text * scale_factor)
    font_size_counter = max(font_size_counter, 20)
    font_size_top_text = max(font_size_top_text, 10)

    # FIX: Scale down font size for all positions except "center"
    if counter_position != "center":
        font_size_counter = int(font_size_counter * 0.6)

    try:
        font_paths = [
            "C:/Windows/Fonts/arial.ttf", "/System/Library/Fonts/Supplemental/Arial.ttf",
            "/usr/share/fonts/truetype/msttcorefonts/Arial.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
        ]
        selected_font_path = None
        for p in font_paths:
            if os.path.exists(p):
                selected_font_path = p
                break
        if selected_font_path:
            font_counter = ImageFont.truetype(selected_font_path, font_size_counter)
            font_top_text = ImageFont.truetype(selected_font_path, font_size_top_text)
        else:
            font_counter = ImageFont.load_default()
            font_top_text = ImageFont.load_default()
            print("Warning: Arial font not found. Using default font.")
    except IOError:
        font_counter = ImageFont.load_default()
        font_top_text = ImageFont.load_default()
        print("Warning: Error loading font. Using default font.")

    bbox_counter = d.textbbox((0,0), time_str, font=font_counter)
    text_width_counter = bbox_counter[2] - bbox_counter[0]
    text_height_counter = bbox_counter[3] - bbox_counter[1]

    # --- Update counter position calculation logic ---
    if counter_position == "center":
        x_counter = (img.width - text_width_counter) / 2
        y_counter = (img.height - text_height_counter) / 2
        if top_text:
            num_lines = top_text.count('\n') + 1
            y_offset_for_top_text = font_size_top_text * num_lines * 0.5
            y_counter += y_offset_for_top_text
            y_counter -= (height * 0.1) * scale_factor
    elif counter_position == "top-center":
        x_counter = (img.width - text_width_counter) / 2
        y_counter = margin_px
    elif counter_position == "top-right":
        x_counter = width - text_width_counter - margin_px
        y_counter = margin_px
    elif counter_position == "top-left":
        x_counter = margin_px
        y_counter = margin_px
    elif counter_position == "bottom-left":
        x_counter = margin_px
        y_counter = height - text_height_counter - margin_px
    elif counter_position == "bottom-right":
        x_counter = width - text_width_counter - margin_px
        y_counter = height - text_height_counter - margin_px
    else: # Fallback to center
        x_counter = (img.width - text_width_counter) / 2
        y_counter = (img.height - text_height_counter) / 2

    d.text((x_counter, y_counter), time_str, font=font_counter, fill=font_color)

    if top_text:
        lines = top_text.split('\n')
        y_offset = height * 0.1 * scale_factor
        for line in lines:
            bbox_line = d.textbbox((0,0), line, font=font_top_text)
            text_width_line = bbox_line[2] - bbox_line[0]
            x_line = (img.width - text_width_line) / 2
            d.text((x_line, y_offset), line, font=font_top_text, fill=font_color)
            y_offset += font_size_top_text * 1.2

    return np.array(img)

def generate_countdown_video(duration_seconds, fps=4, output_filename="countdown_video.mp4",
                             background_image_path=None, resolution=(1080, 1920), top_text=None,
                             use_h264_fourcc=False, gpu_encoder=None, counter_position="center",
                             font_color=(255, 255, 255), crf=23, preset='medium', tune=None,
                             margin_px=20):
    """
    Generates a countdown video.
    """
    width, height = resolution
    print(f"Starting video generation: Duration {duration_seconds}s, FPS {fps}, Resolution {width}x{height}, Counter Position: {counter_position}, Font Color: {font_color}, CRF: {crf}, Preset: {preset}, Tune: {tune}, Margin: {margin_px}px")

    background_image_pil = None
    if background_image_path:
        try:
            if not os.path.exists(background_image_path):
                raise FileNotFoundError(f"File not found: {background_image_path}")
            img_temp = Image.open(background_image_path)
            if img_temp.mode == 'RGBA':
                print(f"Converting background image '{background_image_path}' from RGBA (32bit) to RGB (24bit).")
                img_temp = img_temp.convert('RGB')
            elif img_temp.mode != 'RGB':
                print(f"Converting background image '{background_image_path}' from {img_temp.mode} to RGB.")
                img_temp = img_temp.convert('RGB')
            background_image_pil = img_temp.resize(resolution, Image.LANCZOS)
            print(f"Loaded background image '{background_image_path}' and resized to {width}x{height}.")
        except FileNotFoundError as e:
            print(f"Error: {e}")
            print("Proceeding with a black background.")
        except Exception as e:
            print(f"Error: An issue occurred while loading or processing the background image: {e}")
            print("Proceeding with a black background.")

    def make_frame_with_args(t):
        return make_frame(t, resolution, duration_seconds, background_image_pil, top_text, counter_position, font_color, margin_px)

    clip = VideoClip(make_frame_with_args, duration=float(duration_seconds))
    ffmpeg_extra_params = []
    output_codec = 'libx264'
    if gpu_encoder:
        output_codec = gpu_encoder
        print(f"Using GPU encoder '{gpu_encoder}'.")
    ffmpeg_extra_params.extend(['-crf', str(crf), '-preset', preset])
    if tune:
        ffmpeg_extra_params.extend(['-tune', tune])
    if use_h264_fourcc:
        ffmpeg_extra_params.extend(['-tag:v', 'avc1'])
    
    clip.write_videofile(
        output_filename,
        fps=fps,
        codec=output_codec,
        ffmpeg_params=ffmpeg_extra_params
    )
    print(f"Video successfully generated: {output_filename}")

def create_gui():
    """
    Builds and runs the GUI.
    """
    def generate_video_from_gui():
        try:
            duration = int(duration_entry.get())
            output_file = output_entry.get()
            if not output_file:
                messagebox.showerror("Error", "Please specify an output filename.")
                return

            resolution_str = resolution_entry.get()
            width_str, height_str = resolution_str.lower().split('x')
            resolution = (int(width_str), int(height_str))
            if resolution[0] <= 0 or resolution[1] <= 0:
                raise ValueError("Resolution width and height must be positive integers.")

            background_image = bg_image_entry.get() if bg_image_entry.get() else None
            top_text = top_text_entry.get().replace('\\n', '\n') if top_text_entry.get() else None
            crf = int(crf_entry.get())
            preset = preset_combobox.get()
            tune = tune_combobox.get() if tune_combobox.get() else None
            counter_position = counter_position_combobox.get()
            
            color_value = font_color_var.get()
            # If the color value is already an RGB tuple (from initial setting or direct input of RGB)
            if isinstance(color_value, tuple):
                selected_font_color = color_value
            else: # Otherwise, it's a string (hex, named, or rgb string from user input)
                selected_font_color = parse_color_string(color_value)
            
            margin_px = 20
            if counter_position in ["top-left", "top-right", "bottom-left", "bottom-right", "top-center"]:
                margin_px = parse_margin_string(margin_entry.get(), resolution)
            
            messagebox.showinfo("Info", "Starting video generation...")
            generate_countdown_video(
                duration_seconds=duration,
                output_filename=output_file,
                background_image_path=background_image,
                resolution=resolution,
                top_text=top_text,
                crf=crf,
                preset=preset,
                tune=tune,
                counter_position=counter_position,
                font_color=selected_font_color,
                margin_px=margin_px
            )
            messagebox.showinfo("Success", "Video generation completed!")
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred during video generation: {e}")

    def choose_color():
        # askcolor returns a tuple: (RGB_tuple, hex_string)
        color_code_rgb, color_code_hex = colorchooser.askcolor(title="Select Font Color", initialcolor=font_color_entry.get())
        if color_code_hex: # Check if a color was actually selected (not cancelled)
            font_color_var.set(color_code_hex) # Set the StringVar to the hex code
            font_color_entry.delete(0, tk.END)
            font_color_entry.insert(0, color_code_hex) # Update the entry widget
            color_preview.config(bg=color_code_hex) # Update the preview swatch

    # --- GUI main window and widget setup ---
    root = tk.Tk()
    root.title("Countdown Video Generator")
    main_frame = ttk.Frame(root, padding="10")
    main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))

    ttk.Label(main_frame, text="Output Filename:").grid(column=0, row=0, sticky=tk.W)
    output_entry = ttk.Entry(main_frame, width=40)
    output_entry.grid(column=1, row=0, sticky=(tk.W, tk.E))
    output_entry.insert(0, "countdown_video.mp4")

    ttk.Label(main_frame, text="Video Duration (seconds):").grid(column=0, row=1, sticky=tk.W)
    duration_entry = ttk.Entry(main_frame, width=10)
    duration_entry.grid(column=1, row=1, sticky=tk.W)
    duration_entry.insert(0, "3600")

    def browse_bg_image():
        filename = filedialog.askopenfilename(title="Select Background Image", filetypes=[("Image Files", "*.png;*.jpg;*.jpeg"), ("All Files", "*.*")])
        bg_image_entry.delete(0, tk.END)
        bg_image_entry.insert(0, filename)
    ttk.Label(main_frame, text="Background Image (PNG/JPG):").grid(column=0, row=2, sticky=tk.W)
    bg_image_entry = ttk.Entry(main_frame, width=40)
    bg_image_entry.grid(column=1, row=2, sticky=(tk.W, tk.E))
    bg_image_button = ttk.Button(main_frame, text="Browse", command=browse_bg_image)
    bg_image_button.grid(column=2, row=2)

    ttk.Label(main_frame, text="Resolution (WIDTHxHEIGHT):").grid(column=0, row=3, sticky=tk.W)
    resolution_entry = ttk.Entry(main_frame, width=15)
    resolution_entry.grid(column=1, row=3, sticky=tk.W)
    resolution_entry.insert(0, "624x912")

    ttk.Label(main_frame, text="Top Text:").grid(column=0, row=4, sticky=tk.W)
    top_text_entry = ttk.Entry(main_frame, width=40)
    top_text_entry.grid(column=1, row=4, sticky=(tk.W, tk.E))
    top_text_entry.insert(0, "Time remaining until\nthe event")

    ttk.Label(main_frame, text="Font Color:").grid(column=0, row=5, sticky=tk.W)
    font_color_var = tk.StringVar(value="#ffffff") # Initialize with a hex color string
    font_color_entry = ttk.Entry(main_frame, width=15, textvariable=font_color_var)
    font_color_entry.grid(column=1, row=5, sticky=tk.W)
    color_button = ttk.Button(main_frame, text="Select Color", command=choose_color)
    color_button.grid(column=2, row=5, sticky=tk.W, padx=(5, 0))
    color_preview = tk.Label(main_frame, width=2, relief="sunken", borderwidth=1, bg="#ffffff")
    color_preview.grid(column=2, row=5, sticky=tk.E, padx=(5, 0))

    ttk.Label(main_frame, text="CRF (Quality):").grid(column=0, row=6, sticky=tk.W)
    crf_entry = ttk.Entry(main_frame, width=10)
    crf_entry.grid(column=1, row=6, sticky=tk.W)
    crf_entry.insert(0, "23")

    ttk.Label(main_frame, text="Preset (Speed/Compression):").grid(column=0, row=7, sticky=tk.W)
    preset_combobox = ttk.Combobox(main_frame, values=["ultrafast", "superfast", "fast", "medium", "slow", "slower", "veryslow"])
    preset_combobox.grid(column=1, row=7, sticky=tk.W)
    preset_combobox.set("veryslow")

    ttk.Label(main_frame, text="Tune (Content):").grid(column=0, row=8, sticky=tk.W)
    tune_combobox = ttk.Combobox(main_frame, values=["", "film", "animation", "grain", "stillimage", "fastdecode", "zerolatency"])
    tune_combobox.grid(column=1, row=8, sticky=tk.W)
    tune_combobox.set("fastdecode")

    # --- Extended counter position options ---
    ttk.Label(main_frame, text="Counter Position:").grid(column=0, row=9, sticky=tk.W)
    counter_position_combobox = ttk.Combobox(main_frame, values=["center", "top-left", "top-right", "bottom-left", "bottom-right", "top-center"])
    counter_position_combobox.grid(column=1, row=9, sticky=tk.W)
    counter_position_combobox.set("center")

    # Margin input field (always active)
    ttk.Label(main_frame, text="Margin (px, %):").grid(column=0, row=10, sticky=tk.W)
    margin_entry = ttk.Entry(main_frame, width=15)
    margin_entry.grid(column=1, row=10, sticky=tk.W)
    margin_entry.insert(0, "48px")

    generate_button = ttk.Button(main_frame, text="Generate Video", command=generate_video_from_gui)
    generate_button.grid(column=0, row=11, columnspan=3, pady=10)

    for child in main_frame.winfo_children():
        child.grid_configure(padx=5, pady=5)
    
    root.mainloop()

if __name__ == "__main__":
    create_gui()