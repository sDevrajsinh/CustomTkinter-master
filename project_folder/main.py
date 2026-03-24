import os
import cv2
import customtkinter as ctk
from PIL import Image
from tkinter import filedialog

# Set the appearance mode and color theme
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class ModernMediaApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # --- Window Setup ---
        self.title("Modern Media App")
        self.geometry("800x600")
        self.minsize(600, 400)
        
        # Configure layout: 1 row, 2 columns (sidebar and main content)
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

        # ====== Sidebar ======
        self.sidebar_frame = ctk.CTkFrame(self, width=150, corner_radius=0)
        self.sidebar_frame.grid(row=0, column=0, sticky="nsew")
        self.sidebar_frame.grid_rowconfigure(4, weight=1) # Push content to top

        self.logo_label = ctk.CTkLabel(self.sidebar_frame, text="Media App", font=ctk.CTkFont(size=20, weight="bold"))
        self.logo_label.grid(row=0, column=0, padx=20, pady=(20, 10))

        # Sidebar Buttons
        self.home_button = ctk.CTkButton(self.sidebar_frame, text="Home", command=lambda: self.select_frame("home"))
        self.home_button.grid(row=1, column=0, padx=20, pady=10)

        self.photo_button = ctk.CTkButton(self.sidebar_frame, text="Photo Viewer", command=lambda: self.select_frame("photo"))
        self.photo_button.grid(row=2, column=0, padx=20, pady=10)

        self.video_button = ctk.CTkButton(self.sidebar_frame, text="Video Player", command=lambda: self.select_frame("video"))
        self.video_button.grid(row=3, column=0, padx=20, pady=10)

        # ====== Main Content Frames ======
        self.home_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.photo_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.video_frame = ctk.CTkFrame(self, fg_color="transparent")

        self.setup_home_frame()
        self.setup_photo_frame()
        self.setup_video_frame()

        # State Variables
        self.current_frame_name = None
        self.video_capture = None
        self.video_playing = False
        self.video_after_id = None
        self.current_tk_image = None
        
        # Paths for Media Setup
        self.base_dir = os.path.dirname(os.path.abspath(__file__))
        
        # Initialize with Home Page
        self.select_frame("home")

    def select_frame(self, name):
        if self.current_frame_name == name:
            return
            
        self.current_frame_name = name

        # Update button colors based on selection
        self.home_button.configure(fg_color=("gray75", "gray25") if name == "home" else "transparent")
        self.photo_button.configure(fg_color=("gray75", "gray25") if name == "photo" else "transparent")
        self.video_button.configure(fg_color=("gray75", "gray25") if name == "video" else "transparent")

        # Hide all frames
        self.home_frame.grid_forget()
        self.photo_frame.grid_forget()
        self.video_frame.grid_forget()
        
        # If we switch away from the video frame, pause/stop the video
        if name != "video":
            self.stop_video()

        # Show selected frame
        if name == "home":
            self.home_frame.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)
        elif name == "photo":
            self.photo_frame.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)
        elif name == "video":
            self.video_frame.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)

    # --- Setup Frames ---
    
    def setup_home_frame(self):
        self.home_frame.grid_rowconfigure(0, weight=1)
        self.home_frame.grid_columnconfigure(0, weight=1)
        
        welcome_label = ctk.CTkLabel(
            self.home_frame, 
            text="Welcome to the Modern Media App\n\nSelect 'Photo Viewer' or 'Video Player'\nfrom the sidebar.",
            font=ctk.CTkFont(size=24, weight="bold")
        )
        welcome_label.grid(row=0, column=0)

    def setup_photo_frame(self):
        # Allow expanding the image display area
        self.photo_frame.grid_rowconfigure(1, weight=1)
        self.photo_frame.grid_columnconfigure(0, weight=1)

        # Top controls
        controls_frame = ctk.CTkFrame(self.photo_frame, fg_color="transparent")
        controls_frame.grid(row=0, column=0, pady=10, sticky="ew")
        controls_frame.grid_columnconfigure(0, weight=1)

        load_btn = ctk.CTkButton(controls_frame, text="Load Image", command=self.load_image)
        load_btn.grid(row=0, column=0, pady=10)

        # Image display area (center content in frames)
        self.image_display = ctk.CTkLabel(self.photo_frame, text="No Image Loaded", anchor="center")
        self.image_display.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)

    def setup_video_frame(self):
        # Allow expanding the video display area
        self.video_frame.grid_rowconfigure(1, weight=1)
        self.video_frame.grid_columnconfigure(0, weight=1)

        # Top controls
        controls_frame = ctk.CTkFrame(self.video_frame, fg_color="transparent")
        controls_frame.grid(row=0, column=0, pady=10, sticky="ew")
        
        # Center the control buttons
        controls_frame.grid_columnconfigure(0, weight=1)
        controls_frame.grid_columnconfigure(4, weight=1)

        self.load_vid_btn = ctk.CTkButton(controls_frame, text="Load Video", command=self.load_video)
        self.load_vid_btn.grid(row=0, column=1, padx=10, pady=10)

        self.play_vid_btn = ctk.CTkButton(controls_frame, text="Play", command=self.play_video, state="disabled")
        self.play_vid_btn.grid(row=0, column=2, padx=10, pady=10)

        self.stop_vid_btn = ctk.CTkButton(controls_frame, text="Stop", command=self.stop_video, state="disabled")
        self.stop_vid_btn.grid(row=0, column=3, padx=10, pady=10)

        # Video display area
        self.video_display = ctk.CTkLabel(self.video_frame, text="No Video Loaded", anchor="center")
        self.video_display.grid(row=1, column=0, sticky="nsew", padx=10, pady=10)

    # --- Photo Viewer Logic ---
    
    def load_image(self):
        # Ask user to pick an image file, default to our images directory
        initial_dir = os.path.join(self.base_dir, "images")
        if not os.path.exists(initial_dir):
            initial_dir = self.base_dir
            
        file_path = filedialog.askopenfilename(
            title="Select an Image",
            initialdir=initial_dir,
            filetypes=[("Image Files", "*.jpg *.jpeg *.png *.bmp *.webp")]
        )
        if file_path:
            try:
                img = Image.open(file_path)
                
                # Resize image while keeping aspect ratio to fit inside the UI
                img.thumbnail((700, 500), Image.Resampling.LANCZOS)
                
                # Create CTkImage from PIL Image
                self.current_tk_image = ctk.CTkImage(light_image=img, dark_image=img, size=img.size)
                
                # Update label to display image
                self.image_display.configure(image=self.current_tk_image, text="")
            except Exception as e:
                self.image_display.configure(text=f"Error loading image:\n{str(e)}", image=None)

    # --- Video Player Logic ---
    
    def load_video(self):
        # Ask user to pick a video file, default to our videos directory
        initial_dir = os.path.join(self.base_dir, "videos")
        if not os.path.exists(initial_dir):
            initial_dir = self.base_dir
            
        file_path = filedialog.askopenfilename(
            title="Select a Video",
            initialdir=initial_dir,
            filetypes=[("Video Files", "*.mp4 *.avi *.mov *.mkv")]
        )
        if file_path:
            self.stop_video()
            
            # Release previous video capture object if exists
            if self.video_capture is not None:
                self.video_capture.release()
            
            # Start new video capture
            self.video_capture = cv2.VideoCapture(file_path)
            if self.video_capture.isOpened():
                self.video_display.configure(text="Video Loaded. Press Play.", image=None)
                self.play_vid_btn.configure(state="normal")
                self.stop_vid_btn.configure(state="normal", text="Stop")
            else:
                self.video_display.configure(text="Error loading video.")
                self.video_capture = None
                self.play_vid_btn.configure(state="disabled")
                self.stop_vid_btn.configure(state="disabled")

    def play_video(self):
        if self.video_capture and not self.video_playing:
            self.video_playing = True
            
            # Adjust button states for active playback
            self.play_vid_btn.configure(state="disabled")
            self.stop_vid_btn.configure(state="normal", text="Pause")
            
            self.update_video_frame()

    def stop_video(self):
        if not self.video_playing:
            # If already paused/stopped and clicked again, reset to start.
            if self.video_capture:
                self.video_capture.set(cv2.CAP_PROP_POS_FRAMES, 0)
                self.video_display.configure(image=None, text="Video Stopped/Reset. Press Play to start.")
            return

        self.video_playing = False
        
        # Cancel any pending GUI updates to stop video loop
        if self.video_after_id:
            self.after_cancel(self.video_after_id)
            self.video_after_id = None
            
        self.play_vid_btn.configure(state="normal")
        self.stop_vid_btn.configure(text="Reset")

    def update_video_frame(self):
        # Core loop for reading and displaying video frame by frame
        if self.video_playing and self.video_capture:
            ret, frame = self.video_capture.read()
            if ret:
                # Convert frame from BGR (OpenCV) to RGB (Pillow/Tkinter)
                frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                
                # Create PIL Image
                img = Image.fromarray(frame_rgb)
                
                # Resize frame to fit UI
                img.thumbnail((700, 500), Image.Resampling.LANCZOS)
                
                # Create and set CTkImage
                tk_img = ctk.CTkImage(light_image=img, dark_image=img, size=img.size)
                self.video_display.configure(image=tk_img, text="")
                
                # Ensure the image is not garbage collected
                self.video_display.image = tk_img
                
                # Schedule next frame update (approx 30 fps -> 33 ms delay)
                self.video_after_id = self.after(33, self.update_video_frame)
            else:
                # Video ended
                self.video_playing = False
                self.play_vid_btn.configure(state="normal")
                self.stop_vid_btn.configure(text="Reset")
                self.video_display.configure(text="Video Finished.", image=None)

    def on_closing(self):
        # Clean up process on closing the window
        self.stop_video()
        if self.video_capture:
            self.video_capture.release()
        self.destroy()

if __name__ == "__main__":
    app = ModernMediaApp()
    # Attach our cleanup method to the window close event
    app.protocol("WM_DELETE_WINDOW", app.on_closing)
    app.mainloop()
