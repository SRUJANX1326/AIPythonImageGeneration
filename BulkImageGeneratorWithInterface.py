import kivy
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.filechooser import FileChooserListView
from kivy.uix.progressbar import ProgressBar
from kivy.uix.popup import Popup
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
from kivy.uix.textinput import TextInput
from kivy.clock import Clock
from kivy.graphics import Color, RoundedRectangle
from kivy.uix.widget import Widget
from kivy.animation import Animation
import pandas as pd
import requests
import os
import zipfile
import threading
import time
from io import BytesIO
from PIL import Image
import json
import hashlib

kivy.require('2.0.0')

class ColoredWidget(Widget):
    def __init__(self, color=(1, 1, 1, 1), **kwargs):
        super().__init__(**kwargs)
        with self.canvas.before:
            Color(*color)
            self.rect = RoundedRectangle(size=self.size, pos=self.pos, radius=[10])
        self.bind(size=self._update_rect, pos=self._update_rect)
    
    def _update_rect(self, instance, value):
        self.rect.pos = instance.pos
        self.rect.size = instance.size

class AnimatedButton(Button):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.background_normal = ''
        self.background_color = (0.2, 0.6, 0.9, 1)
        self.bind(on_press=self.animate_press)
        self.bind(on_release=self.animate_release)
    
    def animate_press(self, instance):
        anim = Animation(background_color=(0.1, 0.4, 0.7, 1), duration=0.1)
        anim.start(instance)
    
    def animate_release(self, instance):
        anim = Animation(background_color=(0.2, 0.6, 0.9, 1), duration=0.1)
        anim.start(instance)

class ImageGenerator:
    def __init__(self):
        # Using Pollinations AI - Free and no API key required
        self.base_url = "https://image.pollinations.ai/prompt/"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    def generate_image(self, prompt, width=1024, height=1024):
        """Generate image using Pollinations AI"""
        try:
            # Clean and encode the prompt
            clean_prompt = prompt.strip().replace(' ', '%20').replace('#', '%23').replace('&', '%26')
            url = f"{self.base_url}{clean_prompt}?width={width}&height={height}&nologo=true&enhance=true&seed={int(time.time())}"
            
            print(f"Requesting image from: {url[:100]}...")
            
            response = self.session.get(url, timeout=90)
            response.raise_for_status()
            
            if len(response.content) < 1000:  # Too small to be a valid image
                print(f"Response too small: {len(response.content)} bytes")
                return None
            
            # Convert to PIL Image
            image = Image.open(BytesIO(response.content))
            
            # Verify image is valid
            if image.size[0] < 100 or image.size[1] < 100:
                print(f"Image too small: {image.size}")
                return None
                
            print(f"Successfully generated image: {image.size}")
            return image
            
        except requests.exceptions.Timeout:
            print(f"Timeout error for prompt: {prompt[:30]}...")
            return None
        except requests.exceptions.RequestException as e:
            print(f"Request error for prompt '{prompt[:30]}...': {str(e)}")
            return None
        except Exception as e:
            print(f"Error generating image for prompt '{prompt[:30]}...': {str(e)}")
            return None

class BulkImageGeneratorApp(App):
    def build(self):
        self.title = "AI Bulk Image Generator Pro"
        self.generator = ImageGenerator()
        self.excel_file_path = None
        self.prompts_data = []
        self.generated_images = []
        self.generation_thread = None
        self.is_generating = False
        
        # Main layout
        main_layout = BoxLayout(orientation='vertical', padding=20, spacing=15)
        
        # Add gradient background
        with main_layout.canvas.before:
            Color(0.05, 0.1, 0.2, 1)
            self.bg_rect = RoundedRectangle(size=main_layout.size, pos=main_layout.pos, radius=[15])
        main_layout.bind(size=self._update_bg_rect, pos=self._update_bg_rect)
        
        # Title
        title_layout = BoxLayout(size_hint_y=None, height=80)
        title_widget = ColoredWidget(color=(0.1, 0.2, 0.4, 0.9))
        title_label = Label(
            text="🎨 AI Bulk Image Generator Pro",
            font_size='24sp',
            bold=True,
            color=(1, 1, 1, 1)
        )
        title_widget.add_widget(title_label)
        title_layout.add_widget(title_widget)
        main_layout.add_widget(title_layout)
        
        # File selection section
        file_section = self.create_file_section()
        main_layout.add_widget(file_section)
        
        # Preview section
        self.preview_section = self.create_preview_section()
        main_layout.add_widget(self.preview_section)
        
        # Settings section
        settings_section = self.create_settings_section()
        main_layout.add_widget(settings_section)
        
        # Generation section
        self.generation_section = self.create_generation_section()
        main_layout.add_widget(self.generation_section)
        
        # Status section
        self.status_section = self.create_status_section()
        main_layout.add_widget(self.status_section)
        
        return main_layout
    
    def _update_bg_rect(self, instance, value):
        self.bg_rect.pos = instance.pos
        self.bg_rect.size = instance.size
    
    def create_file_section(self):
        section = BoxLayout(orientation='vertical', size_hint_y=None, height=200, spacing=10)
        
        # Section header
        header = Label(
            text="📁 Select Excel File with Prompts",
            font_size='18sp',
            bold=True,
            color=(0.8, 0.9, 1, 1),
            size_hint_y=None,
            height=40
        )
        section.add_widget(header)
        
        # File chooser and controls
        file_layout = BoxLayout(orientation='horizontal', spacing=10)
        
        # File path display
        self.file_label = Label(
            text="No file selected",
            color=(0.7, 0.7, 0.7, 1),
            text_size=(None, None)
        )
        file_layout.add_widget(self.file_label)
        
        # Browse button
        browse_btn = AnimatedButton(
            text="Browse Excel File",
            size_hint_x=None,
            width=200
        )
        browse_btn.bind(on_press=self.open_file_chooser)
        file_layout.add_widget(browse_btn)
        
        section.add_widget(file_layout)
        return section
    
    def create_preview_section(self):
        section = BoxLayout(orientation='vertical', size_hint_y=0.3, spacing=10)
        
        header = Label(
            text="📋 Prompts Preview",
            font_size='16sp',
            bold=True,
            color=(0.8, 0.9, 1, 1),
            size_hint_y=None,
            height=30
        )
        section.add_widget(header)
        
        # Scrollable preview
        scroll = ScrollView()
        self.preview_layout = GridLayout(cols=1, size_hint_y=None, spacing=5)
        self.preview_layout.bind(minimum_height=self.preview_layout.setter('height'))
        scroll.add_widget(self.preview_layout)
        section.add_widget(scroll)
        
        return section
    
    def create_settings_section(self):
        section = BoxLayout(orientation='vertical', size_hint_y=None, height=150, spacing=10)
        
        header = Label(
            text="⚙️ Generation Settings",
            font_size='16sp',
            bold=True,
            color=(0.8, 0.9, 1, 1),
            size_hint_y=None,
            height=30
        )
        section.add_widget(header)
        
        # Settings grid
        settings_grid = GridLayout(cols=2, spacing=10, size_hint_y=None, height=100)
        
        # Image dimensions
        settings_grid.add_widget(Label(text="Image Width:", color=(0.9, 0.9, 0.9, 1)))
        self.width_input = TextInput(text="1024", multiline=False, size_hint_y=None, height=40)
        settings_grid.add_widget(self.width_input)
        
        settings_grid.add_widget(Label(text="Image Height:", color=(0.9, 0.9, 0.9, 1)))
        self.height_input = TextInput(text="1024", multiline=False, size_hint_y=None, height=40)
        settings_grid.add_widget(self.height_input)
        
        section.add_widget(settings_grid)
        return section
    
    def create_generation_section(self):
        section = BoxLayout(orientation='vertical', size_hint_y=None, height=100, spacing=10)
        
        # Generation controls
        controls_layout = BoxLayout(orientation='horizontal', spacing=15)
        
        self.generate_btn = AnimatedButton(
            text="🚀 Generate All Images",
            size_hint_x=0.6
        )
        self.generate_btn.bind(on_press=self.start_generation)
        controls_layout.add_widget(self.generate_btn)
        
        self.stop_btn = AnimatedButton(
            text="⏹️ Stop",
            size_hint_x=0.2,
            background_color=(0.8, 0.3, 0.3, 1)
        )
        self.stop_btn.bind(on_press=self.stop_generation)
        controls_layout.add_widget(self.stop_btn)
        
        self.download_btn = AnimatedButton(
            text="💾 Download ZIP",
            size_hint_x=0.2,
            background_color=(0.3, 0.7, 0.3, 1)
        )
        self.download_btn.bind(on_press=self.download_images)
        controls_layout.add_widget(self.download_btn)
        
        section.add_widget(controls_layout)
        
        # Progress bar
        self.progress_bar = ProgressBar(max=100, value=0, size_hint_y=None, height=20)
        section.add_widget(self.progress_bar)
        
        return section
    
    def create_status_section(self):
        section = BoxLayout(orientation='vertical', size_hint_y=0.2, spacing=10)
        
        header = Label(
            text="📊 Generation Status",
            font_size='16sp',
            bold=True,
            color=(0.8, 0.9, 1, 1),
            size_hint_y=None,
            height=30
        )
        section.add_widget(header)
        
        # Status info
        status_grid = GridLayout(cols=2, spacing=10)
        
        status_grid.add_widget(Label(text="Total Prompts:", color=(0.9, 0.9, 0.9, 1)))
        self.total_label = Label(text="0", color=(0.6, 0.8, 1, 1))
        status_grid.add_widget(self.total_label)
        
        status_grid.add_widget(Label(text="Generated:", color=(0.9, 0.9, 0.9, 1)))
        self.generated_label = Label(text="0", color=(0.3, 0.8, 0.3, 1))
        status_grid.add_widget(self.generated_label)
        
        status_grid.add_widget(Label(text="Failed:", color=(0.9, 0.9, 0.9, 1)))
        self.failed_label = Label(text="0", color=(0.8, 0.3, 0.3, 1))
        status_grid.add_widget(self.failed_label)
        
        status_grid.add_widget(Label(text="Current:", color=(0.9, 0.9, 0.9, 1)))
        self.current_label = Label(text="Ready", color=(0.9, 0.9, 0.6, 1))
        status_grid.add_widget(self.current_label)
        
        section.add_widget(status_grid)
        return section
    
    def open_file_chooser(self, instance):
        content = BoxLayout(orientation='vertical', spacing=10)
        
        filechooser = FileChooserListView(
            filters=['*.xlsx', '*.xls'],
            path=os.getcwd()
        )
        content.add_widget(filechooser)
        
        buttons_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=50, spacing=10)
        
        select_btn = Button(text="Select", size_hint_x=0.5)
        cancel_btn = Button(text="Cancel", size_hint_x=0.5)
        
        buttons_layout.add_widget(select_btn)
        buttons_layout.add_widget(cancel_btn)
        content.add_widget(buttons_layout)
        
        popup = Popup(
            title="Choose Excel File",
            content=content,
            size_hint=(0.8, 0.8)
        )
        
        def select_file(instance):
            if filechooser.selection:
                self.load_excel_file(filechooser.selection[0])
            popup.dismiss()
        
        def cancel_selection(instance):
            popup.dismiss()
        
        select_btn.bind(on_press=select_file)
        cancel_btn.bind(on_press=cancel_selection)
        
        popup.open()
    
    def load_excel_file(self, file_path):
        try:
            self.excel_file_path = file_path
            self.file_label.text = f"Selected: {os.path.basename(file_path)}"
            
            # Load Excel data
            df = pd.read_excel(file_path)
            
            # Assume first column contains prompts
            if len(df.columns) > 0:
                self.prompts_data = df.iloc[:, 0].dropna().tolist()
                self.total_label.text = str(len(self.prompts_data))
                
                # Update preview
                self.update_preview()
                
                self.show_popup("Success", f"Loaded {len(self.prompts_data)} prompts from Excel file!")
            else:
                self.show_popup("Error", "Excel file appears to be empty!")
                
        except Exception as e:
            self.show_popup("Error", f"Failed to load Excel file: {str(e)}")
    
    def update_preview(self):
        self.preview_layout.clear_widgets()
        
        for i, prompt in enumerate(self.prompts_data[:10]):  # Show first 10
            prompt_widget = BoxLayout(orientation='horizontal', size_hint_y=None, height=30)
            
            index_label = Label(
                text=f"{i+1}.",
                size_hint_x=None,
                width=50,
                color=(0.7, 0.7, 0.7, 1)
            )
            prompt_widget.add_widget(index_label)
            
            prompt_label = Label(
                text=str(prompt)[:100] + "..." if len(str(prompt)) > 100 else str(prompt),
                text_size=(None, None),
                color=(0.9, 0.9, 0.9, 1)
            )
            prompt_widget.add_widget(prompt_label)
            
            self.preview_layout.add_widget(prompt_widget)
        
        if len(self.prompts_data) > 10:
            more_label = Label(
                text=f"... and {len(self.prompts_data) - 10} more prompts",
                size_hint_y=None,
                height=30,
                color=(0.6, 0.6, 0.6, 1)
            )
            self.preview_layout.add_widget(more_label)
    
    def start_generation(self, instance):
        if not self.prompts_data:
            self.show_popup("Error", "Please load an Excel file with prompts first!")
            return
        
        if self.is_generating:
            self.show_popup("Info", "Generation is already in progress!")
            return
        
        # Reset counters and progress
        self.is_generating = True
        self.generated_images = []
        self.progress_bar.value = 0
        self.generated_label.text = "0"
        self.failed_label.text = "0"
        self.current_label.text = "Starting..."
        
        self.generate_btn.text = "⏳ Generating..."
        self.generate_btn.disabled = True
        
        print(f"Starting generation of {len(self.prompts_data)} images...")
        
        # Start generation in separate thread
        self.generation_thread = threading.Thread(target=self.generate_images_thread)
        self.generation_thread.daemon = True
        self.generation_thread.start()
    
    def generate_images_thread(self):
        try:
            width = int(self.width_input.text) if self.width_input.text.isdigit() else 1024
            height = int(self.height_input.text) if self.height_input.text.isdigit() else 1024
            
            total_prompts = len(self.prompts_data)
            generated_count = 0
            failed_count = 0
            
            print(f"Starting generation for {total_prompts} prompts...")
            
            for i, prompt in enumerate(self.prompts_data):
                if not self.is_generating:  # Check if stopped
                    print("Generation stopped by user")
                    break
                
                print(f"Processing prompt {i+1}/{total_prompts}: {prompt[:50]}...")
                
                # Update current status (fix lambda closure issue)
                def update_current_status(dt, current_prompt=prompt, index=i+1):
                    self.current_label.text = f"[{index}/{total_prompts}] {current_prompt[:25]}..."
                
                Clock.schedule_once(update_current_status, 0)
                
                # Generate image with retry logic
                image = None
                max_retries = 3
                for attempt in range(max_retries):
                    try:
                        image = self.generator.generate_image(prompt, width, height)
                        if image:
                            break
                        else:
                            print(f"Attempt {attempt + 1} failed for prompt: {prompt[:30]}...")
                            time.sleep(2)  # Wait before retry
                    except Exception as e:
                        print(f"Error on attempt {attempt + 1}: {str(e)}")
                        time.sleep(2)
                
                if image:
                    # Save to memory
                    image_data = {
                        'prompt': prompt,
                        'image': image,
                        'filename': f"image_{i+1:04d}_{hashlib.md5(prompt.encode()).hexdigest()[:8]}.jpg"
                    }
                    self.generated_images.append(image_data)
                    generated_count += 1
                    print(f"Successfully generated image {generated_count}")
                else:
                    failed_count += 1
                    print(f"Failed to generate image for prompt: {prompt[:30]}...")
                
                # Update progress (fix lambda closure issue)
                progress_value = ((i + 1) / total_prompts) * 100
                def update_progress(dt, prog=progress_value):
                    self.progress_bar.value = prog
                Clock.schedule_once(update_progress, 0)
                
                # Update status labels (fix lambda closure issue)
                def update_generated(dt, count=generated_count):
                    self.generated_label.text = str(count)
                def update_failed(dt, count=failed_count):
                    self.failed_label.text = str(count)
                
                Clock.schedule_once(update_generated, 0)
                Clock.schedule_once(update_failed, 0)
                
                # Delay between requests to avoid rate limiting
                time.sleep(2)
            
            print(f"Generation completed. Generated: {generated_count}, Failed: {failed_count}")
            
            # Generation completed
            Clock.schedule_once(self.generation_completed, 0)
            
        except Exception as e:
            print(f"Critical error in generation thread: {str(e)}")
            Clock.schedule_once(
                lambda dt: self.show_popup("Error", f"Generation failed: {str(e)}"),
                0
            )
            Clock.schedule_once(self.generation_completed, 0)
    
    def generation_completed(self, dt):
        self.is_generating = False
        self.generate_btn.text = "🚀 Generate All Images"
        self.generate_btn.disabled = False
        self.current_label.text = "Completed"
        
        if self.generated_images:
            self.show_popup("Success", f"Generation completed! {len(self.generated_images)} images generated.")
        else:
            self.show_popup("Warning", "No images were generated successfully.")
    
    def stop_generation(self, instance):
        if self.is_generating:
            self.is_generating = False
            self.current_label.text = "Stopping..."
    
    def download_images(self, instance):
        if not self.generated_images:
            self.show_popup("Error", "No images to download! Generate some images first.")
            return
        
        try:
            # Create ZIP file
            zip_filename = f"generated_images_{int(time.time())}.zip"
            
            with zipfile.ZipFile(zip_filename, 'w', zipfile.ZIP_DEFLATED) as zipf:
                for image_data in self.generated_images:
                    # Convert PIL image to bytes
                    img_bytes = BytesIO()
                    image_data['image'].save(img_bytes, format='JPEG', quality=95)
                    img_bytes.seek(0)
                    
                    # Add to ZIP
                    zipf.writestr(image_data['filename'], img_bytes.getvalue())
                
                # Add prompts list
                prompts_text = "\n".join([f"{i+1}. {img['prompt']}" for i, img in enumerate(self.generated_images)])
                zipf.writestr("prompts_list.txt", prompts_text)
            
            self.show_popup("Success", f"Images saved to {zip_filename}")
            
        except Exception as e:
            self.show_popup("Error", f"Failed to create ZIP file: {str(e)}")
    
    def show_popup(self, title, message):
        content = BoxLayout(orientation='vertical', spacing=10, padding=20)
        content.add_widget(Label(text=message, text_size=(400, None), halign='center'))
        
        close_btn = Button(text="OK", size_hint_y=None, height=50)
        content.add_widget(close_btn)
        
        popup = Popup(
            title=title,
            content=content,
            size_hint=(None, None),
            size=(450, 200)
        )
        
        close_btn.bind(on_press=popup.dismiss)
        popup.open()

if __name__ == '__main__':
    BulkImageGeneratorApp().run()