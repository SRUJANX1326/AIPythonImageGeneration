import kivy
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.progressbar import ProgressBar
from kivy.uix.popup import Popup
from kivy.uix.scrollview import ScrollView
from kivy.uix.gridlayout import GridLayout
from kivy.uix.textinput import TextInput
from kivy.uix.spinner import Spinner
from kivy.uix.slider import Slider
from kivy.uix.checkbox import CheckBox
from kivy.clock import Clock
from kivy.graphics import Color, RoundedRectangle, Rectangle
from kivy.uix.widget import Widget
from kivy.animation import Animation
from kivy.uix.image import Image as KivyImage
import os
import zipfile
import threading
import time
from io import BytesIO
from PIL import Image
import json
import torch
from diffusers import QwenImageEditPipeline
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
class ArchitectureGenerator:
    def __init__(self):
        print("Loading Qwen image generation pipeline...")
        self.pipeline = QwenImageEditPipeline.from_pretrained("Qwen/Qwen-Image-Edit")
        self.pipeline.to(torch.bfloat16)
        self.pipeline.to("cuda")
        self.pipeline.set_progress_bar_config(disable=None)
        print("Pipeline loaded successfully.")
        
        # Architecture-specific view angles
        self.view_angles = {
            "Front Elevation": "architectural front elevation view, straight on perspective",
            "Side Elevation": "architectural side elevation view, profile perspective", 
            "Aerial View": "aerial view from above, bird's eye perspective, drone photography",
            "Perspective View": "architectural perspective view, three-quarter angle",
            "Interior View": "architectural interior view, spacious interior design",
            "Night View": "architectural night view, dramatic lighting, illuminated"
        }
        
        # Architecture styles
        self.architecture_styles = {
            "Modern": "modern architecture, minimalist design, clean lines, glass and steel",
            "Contemporary": "contemporary architecture, current design trends, innovative",
            "Classical": "classical architecture, traditional design, columns and symmetry",
            "Brutalist": "brutalist architecture, concrete, angular geometric forms",
            "Gothic": "gothic architecture, pointed arches, flying buttresses, ornate details",
            "Art Deco": "art deco architecture, geometric patterns, decorative elements",
            "Sustainable": "sustainable architecture, eco-friendly design, green building",
            "Futuristic": "futuristic architecture, avant-garde design, cutting-edge technology"
        }
        
        # Material types
        self.materials = {
            "Glass & Steel": "glass curtain walls, steel frame construction",
            "Concrete": "reinforced concrete, brutalist concrete surfaces",
            "Brick": "red brick construction, traditional masonry",
            "Wood": "timber construction, wooden cladding and beams",
            "Stone": "natural stone construction, limestone or granite",
            "Mixed Materials": "mixed materials, combination of glass, steel, concrete and wood"
        }
    
    def generate_architecture(self, base_prompt, style, material, view_angle, width=1024, height=1024):
        """Generate architectural image using Qwen local pipeline"""
        try:
            # Construct detailed architectural prompt
            style_desc = self.architecture_styles.get(style, "modern architecture")
            material_desc = self.materials.get(material, "contemporary materials")
            view_desc = self.view_angles.get(view_angle, "architectural perspective")

            full_prompt = (
                f"{base_prompt}, {style_desc}, {material_desc}, {view_desc}, "
                f"architectural rendering, professional architectural visualization, "
                f"high quality, photorealistic"
            )

            print(f"Generating {view_angle}: {base_prompt}")

            # Create a blank white base image at the requested resolution
            base_image = Image.new("RGB", (width, height), color=(255, 255, 255))

            inputs = {
                "image": base_image,
                "prompt": full_prompt,
                "generator": torch.manual_seed(int(time.time()) % (2**32)),
                "true_cfg_scale": 4.0,
                "negative_prompt": "blurry, low quality, distorted, unrealistic",
                "num_inference_steps": 50,
            }

            with torch.inference_mode():
                output = self.pipeline(**inputs)
                image = output.images[0]

            if image.size[0] < 100 or image.size[1] < 100:
                print(f"Image too small: {image.size}")
                return None

            print(f"Successfully generated {view_angle}: {image.size}")
            return image

        except Exception as e:
            print(f"Error generating {view_angle}: {str(e)}")
            return None
class ArchitectureGeneratorApp(App):
    def build(self):
        self.title = "AI Architecture Generator Pro"
        self.generator = ArchitectureGenerator()
        self.generated_images = []
        self.generation_thread = None
        self.is_generating = False
        self.current_project = None
        
        # Main container with horizontal layout
        main_container = BoxLayout(orientation='horizontal', padding=0, spacing=0)
        
        # Add dark gradient background
        with main_container.canvas.before:
            Color(0.08, 0.08, 0.12, 1)
            self.bg_rect = Rectangle(size=main_container.size, pos=main_container.pos)
        main_container.bind(size=self._update_bg_rect, pos=self._update_bg_rect)
        
        # Left sidebar for controls
        sidebar = self.create_sidebar()
        main_container.add_widget(sidebar)
        
        # Right main area for preview
        main_area = self.create_main_area()
        main_container.add_widget(main_area)
        
        return main_container
    
    def _update_bg_rect(self, instance, value):
        self.bg_rect.pos = instance.pos
        self.bg_rect.size = instance.size
    
    def create_sidebar(self):
        """Create the left sidebar with controls"""
        sidebar = BoxLayout(
            orientation='vertical', 
            size_hint_x=0.35, 
            padding=[20, 20, 10, 20], 
            spacing=20
        )
        
        # Add sidebar background
        with sidebar.canvas.before:
            Color(0.12, 0.12, 0.18, 1)
            self.sidebar_rect = Rectangle(size=sidebar.size, pos=sidebar.pos)
        sidebar.bind(size=self._update_sidebar_rect, pos=self._update_sidebar_rect)
        
        # App Title
        title_container = BoxLayout(size_hint_y=None, height=60)
        with title_container.canvas.before:
            Color(0.2, 0.4, 0.8, 0.1)
            self.title_bg = RoundedRectangle(size=title_container.size, pos=title_container.pos, radius=[12])
        title_container.bind(size=self._update_title_bg, pos=self._update_title_bg)
        
        title_label = Label(
            text="🏗️ ArchitectAI",
            font_size='22sp',
            bold=True,
            color=(0.3, 0.6, 1, 1)
        )
        title_container.add_widget(title_label)
        sidebar.add_widget(title_container)
        
        # Command Section
        sidebar.add_widget(self.create_modern_command_section())
        
        # Parameters Section
        sidebar.add_widget(self.create_modern_parameters_section())
        
        # Generation Controls
        sidebar.add_widget(self.create_modern_controls_section())
        
        # Status Section
        sidebar.add_widget(self.create_modern_status_section())
        
        return sidebar
    
    def create_main_area(self):
        """Create the main area for image preview"""
        main_area = BoxLayout(orientation='vertical', padding=[10, 20, 20, 20], spacing=15)
        
        # Header
        header = BoxLayout(size_hint_y=None, height=50)
        header_label = Label(
            text="Generated Architecture Views",
            font_size='20sp',
            bold=True,
            color=(0.9, 0.9, 0.9, 1),
            halign='left'
        )
        header_label.text_size = (None, None)
        header.add_widget(header_label)
        
        # Export button in header
        self.export_btn = AnimatedButton(
            text="📦 Export All",
            size_hint_x=None,
            width=120,
            height=40,
            background_color=(0.2, 0.7, 0.4, 1)
        )
        self.export_btn.bind(on_press=self.export_images)
        header.add_widget(self.export_btn)
        
        main_area.add_widget(header)
        
        # Progress bar
        progress_container = BoxLayout(size_hint_y=None, height=30)
        self.progress_bar = ProgressBar(max=100, value=0, size_hint_y=None, height=8)
        with self.progress_bar.canvas.before:
            Color(0.2, 0.2, 0.3, 1)
            self.progress_bg = RoundedRectangle(size=self.progress_bar.size, pos=self.progress_bar.pos, radius=[4])
        self.progress_bar.bind(size=self._update_progress_bg, pos=self._update_progress_bg)
        progress_container.add_widget(self.progress_bar)
        main_area.add_widget(progress_container)
        
        # Image gallery
        scroll = ScrollView()
        self.preview_grid = GridLayout(
            cols=2, 
            size_hint_y=None, 
            spacing=15, 
            padding=10
        )
        self.preview_grid.bind(minimum_height=self.preview_grid.setter('height'))
        scroll.add_widget(self.preview_grid)
        main_area.add_widget(scroll)
        
        return main_area
    
    def _update_sidebar_rect(self, instance, value):
        self.sidebar_rect.pos = instance.pos
        self.sidebar_rect.size = instance.size
    
    def _update_title_bg(self, instance, value):
        self.title_bg.pos = instance.pos
        self.title_bg.size = instance.size
    
    def _update_progress_bg(self, instance, value):
        self.progress_bg.pos = instance.pos
        self.progress_bg.size = instance.size
    
    def create_modern_command_section(self):
        section = BoxLayout(orientation='vertical', size_hint_y=None, height=140, spacing=12)
        
        # Section header
        header = Label(
            text="💭 Describe Your Building",
            font_size='16sp',
            bold=True,
            color=(0.85, 0.85, 0.95, 1),
            size_hint_y=None,
            height=25,
            halign='left'
        )
        header.text_size = (None, None)
        section.add_widget(header)
        
        # Modern command input with rounded corners
        input_container = BoxLayout(size_hint_y=None, height=95)
        with input_container.canvas.before:
            Color(0.15, 0.15, 0.22, 1)
            self.input_bg = RoundedRectangle(size=input_container.size, pos=input_container.pos, radius=[10])
        input_container.bind(size=self._update_input_bg, pos=self._update_input_bg)
        
        self.command_input = TextInput(
            hint_text="e.g., 'Modern glass office tower with curved facade and rooftop garden'",
            multiline=True,
            background_color=(0, 0, 0, 0),  # Transparent
            foreground_color=(0.95, 0.95, 0.95, 1),
            cursor_color=(0.3, 0.6, 1, 1),
            padding=[15, 15],
            font_size='14sp'
        )
        input_container.add_widget(self.command_input)
        section.add_widget(input_container)
        
        return section
    
    def create_modern_parameters_section(self):
        section = BoxLayout(orientation='vertical', size_hint_y=None, height=200, spacing=12)
        
        # Section header
        header = Label(
            text="🎨 Design Parameters",
            font_size='16sp',
            bold=True,
            color=(0.85, 0.85, 0.95, 1),
            size_hint_y=None,
            height=25,
            halign='left'
        )
        header.text_size = (None, None)
        section.add_widget(header)
        
        # Parameters container
        params_container = BoxLayout(orientation='vertical', spacing=10)
        with params_container.canvas.before:
            Color(0.15, 0.15, 0.22, 1)
            self.params_bg = RoundedRectangle(size=params_container.size, pos=params_container.pos, radius=[10])
        params_container.bind(size=self._update_params_bg, pos=self._update_params_bg)
        
        # Style selection
        style_layout = BoxLayout(orientation='vertical', size_hint_y=None, height=50, padding=[15, 10])
        style_label = Label(text="Architecture Style", color=(0.7, 0.7, 0.8, 1), size_hint_y=None, height=20, font_size='12sp', halign='left')
        style_label.text_size = (None, None)
        self.style_spinner = Spinner(
            text='Modern',
            values=list(self.generator.architecture_styles.keys()),
            size_hint_y=None,
            height=30,
            background_color=(0.2, 0.2, 0.3, 1),
            color=(0.9, 0.9, 0.9, 1)
        )
        style_layout.add_widget(style_label)
        style_layout.add_widget(self.style_spinner)
        params_container.add_widget(style_layout)
        
        # Material selection
        material_layout = BoxLayout(orientation='vertical', size_hint_y=None, height=50, padding=[15, 10])
        material_label = Label(text="Primary Materials", color=(0.7, 0.7, 0.8, 1), size_hint_y=None, height=20, font_size='12sp', halign='left')
        material_label.text_size = (None, None)
        self.material_spinner = Spinner(
            text='Glass & Steel',
            values=list(self.generator.materials.keys()),
            size_hint_y=None,
            height=30,
            background_color=(0.2, 0.2, 0.3, 1),
            color=(0.9, 0.9, 0.9, 1)
        )
        material_layout.add_widget(material_label)
        material_layout.add_widget(self.material_spinner)
        params_container.add_widget(material_layout)
        
        # Resolution selection
        res_layout = BoxLayout(orientation='vertical', size_hint_y=None, height=50, padding=[15, 10])
        res_label = Label(text="Image Quality", color=(0.7, 0.7, 0.8, 1), size_hint_y=None, height=20, font_size='12sp', halign='left')
        res_label.text_size = (None, None)
        self.resolution_spinner = Spinner(
            text='High (1024x1024)',
            values=['Standard (512x512)', 'High (1024x1024)', 'Ultra (1536x1536)', 'Max (2048x2048)'],
            size_hint_y=None,
            height=30,
            background_color=(0.2, 0.2, 0.3, 1),
            color=(0.9, 0.9, 0.9, 1)
        )
        res_layout.add_widget(res_label)
        res_layout.add_widget(self.resolution_spinner)
        params_container.add_widget(res_layout)
        
        section.add_widget(params_container)
        return section
    
    def create_modern_controls_section(self):
        section = BoxLayout(orientation='vertical', size_hint_y=None, height=120, spacing=12)
        
        # Main generate button
        self.generate_btn = AnimatedButton(
            text="🚀 Generate 6 Views",
            size_hint_y=None,
            height=50,
            font_size='16sp',
            bold=True
        )
        self.generate_btn.bind(on_press=self.start_generation)
        section.add_widget(self.generate_btn)
        
        # Secondary controls
        controls_row = BoxLayout(orientation='horizontal', spacing=10, size_hint_y=None, height=45)
        
        self.stop_btn = AnimatedButton(
            text="⏹️ Stop",
            background_color=(0.8, 0.3, 0.3, 1),
            font_size='14sp'
        )
        self.stop_btn.bind(on_press=self.stop_generation)
        controls_row.add_widget(self.stop_btn)
        
        self.variations_btn = AnimatedButton(
            text="🎭 Variations",
            background_color=(0.6, 0.3, 0.8, 1),
            font_size='14sp'
        )
        self.variations_btn.bind(on_press=self.create_variations)
        controls_row.add_widget(self.variations_btn)
        
        self.clear_btn = AnimatedButton(
            text="🗑️ Clear",
            background_color=(0.7, 0.5, 0.3, 1),
            font_size='14sp'
        )
        self.clear_btn.bind(on_press=self.clear_all)
        controls_row.add_widget(self.clear_btn)
        
        section.add_widget(controls_row)
        
        return section
    
    def create_modern_status_section(self):
        section = BoxLayout(orientation='vertical', size_hint_y=None, height=100, spacing=8)
        
        # Status container
        status_container = BoxLayout(orientation='vertical', padding=[15, 10])
        with status_container.canvas.before:
            Color(0.1, 0.15, 0.25, 0.8)
            self.status_bg = RoundedRectangle(size=status_container.size, pos=status_container.pos, radius=[8])
        status_container.bind(size=self._update_status_bg, pos=self._update_status_bg)
        
        # Status grid
        status_grid = GridLayout(cols=2, spacing=10, size_hint_y=None, height=70)
        
        # Generated count
        gen_layout = BoxLayout(orientation='vertical')
        gen_count_label = Label(text="Generated", color=(0.6, 0.6, 0.7, 1), font_size='11sp')
        self.generated_label = Label(text="0/6", color=(0.3, 0.8, 0.3, 1), font_size='18sp', bold=True)
        gen_layout.add_widget(gen_count_label)
        gen_layout.add_widget(self.generated_label)
        status_grid.add_widget(gen_layout)
        
        # Current status
        curr_layout = BoxLayout(orientation='vertical')
        curr_status_label = Label(text="Status", color=(0.6, 0.6, 0.7, 1), font_size='11sp')
        self.current_label = Label(text="Ready", color=(0.9, 0.9, 0.6, 1), font_size='13sp', bold=True)
        curr_layout.add_widget(curr_status_label)
        curr_layout.add_widget(self.current_label)
        status_grid.add_widget(curr_layout)
        
        status_container.add_widget(status_grid)
        section.add_widget(status_container)
        
        return section
    
    def _update_input_bg(self, instance, value):
        self.input_bg.pos = instance.pos
        self.input_bg.size = instance.size
    
    def _update_params_bg(self, instance, value):
        self.params_bg.pos = instance.pos
        self.params_bg.size = instance.size
    
    def _update_status_bg(self, instance, value):
        self.status_bg.pos = instance.pos
        self.status_bg.size = instance.size
    
    def create_controls_section(self):
        section = BoxLayout(orientation='vertical', size_hint_y=None, height=120, spacing=10)
        
        # Main generation controls
        main_controls = BoxLayout(orientation='horizontal', spacing=15, size_hint_y=None, height=50)
        
        self.generate_btn = AnimatedButton(
            text="🏗️ Generate 6 Views",
            size_hint_x=0.4
        )
        self.generate_btn.bind(on_press=self.start_generation)
        main_controls.add_widget(self.generate_btn)
        
        self.stop_btn = AnimatedButton(
            text="⏹️ Stop",
            size_hint_x=0.2,
            background_color=(0.8, 0.3, 0.3, 1)
        )
        self.stop_btn.bind(on_press=self.stop_generation)
        main_controls.add_widget(self.stop_btn)
        
        self.variations_btn = AnimatedButton(
            text="🎭 Create Variations",
            size_hint_x=0.4,
            background_color=(0.6, 0.3, 0.8, 1)
        )
        self.variations_btn.bind(on_press=self.create_variations)
        main_controls.add_widget(self.variations_btn)
        
        section.add_widget(main_controls)
        
        # Secondary controls
        secondary_controls = BoxLayout(orientation='horizontal', spacing=15, size_hint_y=None, height=50)
        
        self.save_project_btn = AnimatedButton(
            text="💾 Save Project",
            size_hint_x=0.33,
            background_color=(0.3, 0.7, 0.3, 1)
        )
        self.save_project_btn.bind(on_press=self.save_project)
        secondary_controls.add_widget(self.save_project_btn)
        
        self.export_btn = AnimatedButton(
            text="📦 Export ZIP",
            size_hint_x=0.33,
            background_color=(0.3, 0.6, 0.7, 1)
        )
        self.export_btn.bind(on_press=self.export_images)
        secondary_controls.add_widget(self.export_btn)
        
        self.clear_btn = AnimatedButton(
            text="🗑️ Clear All",
            size_hint_x=0.34,
            background_color=(0.7, 0.5, 0.3, 1)
        )
        self.clear_btn.bind(on_press=self.clear_all)
        secondary_controls.add_widget(self.clear_btn)
        
        section.add_widget(secondary_controls)
        
        # Progress bar
        self.progress_bar = ProgressBar(max=100, value=0, size_hint_y=None, height=20)
        section.add_widget(self.progress_bar)
        
        return section
    
    def create_status_section(self):
        section = BoxLayout(orientation='vertical', size_hint_y=None, height=100, spacing=10)
        
        header = Label(
            text="📊 Generation Status",
            font_size='16sp',
            bold=True,
            color=(0.8, 0.9, 1, 1),
            size_hint_y=None,
            height=30
        )
        section.add_widget(header)
        
        # Status grid
        status_grid = GridLayout(cols=4, spacing=10, size_hint_y=None, height=60)
        
        status_grid.add_widget(Label(text="Generated:", color=(0.9, 0.9, 0.9, 1)))
        self.generated_label = Label(text="0/6", color=(0.3, 0.8, 0.3, 1))
        status_grid.add_widget(self.generated_label)
        
        status_grid.add_widget(Label(text="Current:", color=(0.9, 0.9, 0.9, 1)))
        self.current_label = Label(text="Ready", color=(0.9, 0.9, 0.6, 1))
        status_grid.add_widget(self.current_label)
        
        section.add_widget(status_grid)
        return section
    
    def create_preview_section(self):
        section = BoxLayout(orientation='vertical', size_hint_y=0.4, spacing=10)
        
        header = Label(
            text="🖼️ Generated Views",
            font_size='16sp',
            bold=True,
            color=(0.8, 0.9, 1, 1),
            size_hint_y=None,
            height=30
        )
        section.add_widget(header)
        
        # Scrollable preview grid
        scroll = ScrollView()
        self.preview_grid = GridLayout(cols=3, size_hint_y=None, spacing=10, padding=10)
        self.preview_grid.bind(minimum_height=self.preview_grid.setter('height'))
        scroll.add_widget(self.preview_grid)
        section.add_widget(scroll)
        
        return section
    
    def start_generation(self, instance):
        if not self.command_input.text.strip():
            self.show_popup("Error", "Please enter an architecture description!")
            return
        
        if self.is_generating:
            self.show_popup("Info", "Generation is already in progress!")
            return
        
        # Reset and start generation
        self.is_generating = True
        self.generated_images = []
        self.preview_grid.clear_widgets()
        self.progress_bar.value = 0
        self.generated_label.text = "0/6"
        self.current_label.text = "Starting..."
        
        self.generate_btn.text = "⏳ Generating..."
        self.generate_btn.disabled = True
        
        # Get parameters
        resolution_text = self.resolution_spinner.text
        if "512" in resolution_text:
            width, height = 512, 512
        elif "1536" in resolution_text:
            width, height = 1536, 1536
        elif "2048" in resolution_text:
            width, height = 2048, 2048
        else:
            width, height = 1024, 1024
        
        self.current_project = {
            'command': self.command_input.text.strip(),
            'style': self.style_spinner.text,
            'material': self.material_spinner.text,
            'resolution': f"{width}x{height}",
            'timestamp': int(time.time())
        }
        
        print(f"Starting architecture generation: {self.current_project['command']}")
        
        # Start generation thread
        self.generation_thread = threading.Thread(target=self.generate_architecture_thread)
        self.generation_thread.daemon = True
        self.generation_thread.start()
    
    def generate_architecture_thread(self):
        try:
            command = self.current_project['command']
            style = self.current_project['style']
            material = self.current_project['material']
            resolution = self.current_project['resolution'].split('x')
            width, height = int(resolution[0]), int(resolution[1])
            
            view_angles = list(self.generator.view_angles.keys())
            total_views = len(view_angles)
            
            for i, view_angle in enumerate(view_angles):
                if not self.is_generating:
                    break
                
                # Update status
                def update_current(dt, angle=view_angle, idx=i+1):
                    self.current_label.text = f"Generating {angle} ({idx}/6)"
                Clock.schedule_once(update_current, 0)
                
                # Generate image
                image = self.generator.generate_architecture(
                    command, style, material, view_angle, width, height
                )
                
                if image:
                    image_data = {
                        'view_angle': view_angle,
                        'image': image,
                        'filename': f"{view_angle.lower().replace(' ', '_')}.jpg",
                        'prompt': command,
                        'style': style,
                        'material': material
                    }
                    self.generated_images.append(image_data)
                    
                    # Update preview
                    Clock.schedule_once(lambda dt: self.update_preview(), 0)
                
                # Update progress
                progress = ((i + 1) / total_views) * 100
                def update_progress(dt, prog=progress):
                    self.progress_bar.value = prog
                    self.generated_label.text = f"{len(self.generated_images)}/6"
                Clock.schedule_once(update_progress, 0)
                
                # No delay needed - Qwen runs locally
            
            Clock.schedule_once(self.generation_completed, 0)
            
        except Exception as e:
            print(f"Error in generation thread: {str(e)}")
            Clock.schedule_once(
                lambda dt: self.show_popup("Error", f"Generation failed: {str(e)}"),
                0
            )
            Clock.schedule_once(self.generation_completed, 0)
    
    def generation_completed(self, dt):
        self.is_generating = False
        self.generate_btn.text = "🏗️ Generate 6 Views"
        self.generate_btn.disabled = False
        self.current_label.text = "Completed"
        
        if self.generated_images:
            self.show_popup("Success", f"Generated {len(self.generated_images)} architectural views!")
        else:
            self.show_popup("Warning", "No images were generated successfully.")
    
    def update_preview(self):
        # Clear and repopulate preview grid
        self.preview_grid.clear_widgets()
        
        for image_data in self.generated_images:
            # Create modern image card
            card = BoxLayout(orientation='vertical', size_hint_y=None, height=280, spacing=8)
            
            # Card background
            with card.canvas.before:
                Color(0.15, 0.15, 0.22, 1)
                self.card_bg = RoundedRectangle(size=card.size, pos=card.pos, radius=[12])
            card.bind(size=lambda instance, value, bg=self.card_bg: setattr(bg, 'size', instance.size),
                     pos=lambda instance, value, bg=self.card_bg: setattr(bg, 'pos', instance.pos))
            
            # Image area
            img_container = BoxLayout(size_hint_y=0.8, padding=[10, 10, 10, 5])
            with img_container.canvas.before:
                Color(0.2, 0.25, 0.35, 1)
                self.img_bg = RoundedRectangle(size=img_container.size, pos=img_container.pos, radius=[8])
            img_container.bind(size=lambda instance, value, bg=self.img_bg: setattr(bg, 'size', instance.size),
                              pos=lambda instance, value, bg=self.img_bg: setattr(bg, 'pos', instance.pos))
            
            # Image placeholder with icon
            img_content = BoxLayout(orientation='vertical')
            img_icon = Label(
                text="🏢",
                font_size='40sp',
                color=(0.4, 0.6, 0.9, 1)
            )
            img_content.add_widget(img_icon)
            
            # Success indicator
            success_label = Label(
                text="✅ Generated",
                font_size='12sp',
                color=(0.3, 0.8, 0.3, 1)
            )
            img_content.add_widget(success_label)
            
            img_container.add_widget(img_content)
            card.add_widget(img_container)
            
            # View info section
            info_section = BoxLayout(orientation='vertical', size_hint_y=0.2, padding=[10, 5])
            
            # View angle name
            angle_label = Label(
                text=image_data['view_angle'],
                font_size='14sp',
                bold=True,
                color=(0.9, 0.9, 0.95, 1),
                size_hint_y=0.6,
                halign='center'
            )
            angle_label.text_size = (None, None)
            info_section.add_widget(angle_label)
            
            # Style and material info
            details_label = Label(
                text=f"{image_data['style']} • {image_data['material']}",
                font_size='10sp',
                color=(0.6, 0.6, 0.7, 1),
                size_hint_y=0.4,
                halign='center'
            )
            details_label.text_size = (None, None)
            info_section.add_widget(details_label)
            
            card.add_widget(info_section)
            self.preview_grid.add_widget(card)
    
    def create_variations(self, instance):
        if not self.generated_images:
            self.show_popup("Error", "Generate base images first!")
            return
        
        # Create variations of the current design
        self.show_popup("Info", "Creating variations with different styles and materials...")
        # Implementation would create variations with different parameters
    
    def save_project(self, instance):
        if not self.current_project:
            self.show_popup("Error", "No project to save!")
            return
        
        try:
            project_file = f"architecture_project_{self.current_project['timestamp']}.json"
            with open(project_file, 'w') as f:
                json.dump(self.current_project, f, indent=2)
            
            self.show_popup("Success", f"Project saved as {project_file}")
        except Exception as e:
            self.show_popup("Error", f"Failed to save project: {str(e)}")
    
    def export_images(self, instance):
        if not self.generated_images:
            self.show_popup("Error", "No images to export!")
            return
        
        try:
            zip_filename = f"architecture_{int(time.time())}.zip"
            
            with zipfile.ZipFile(zip_filename, 'w', zipfile.ZIP_DEFLATED) as zipf:
                for image_data in self.generated_images:
                    # Convert PIL image to bytes
                    img_bytes = BytesIO()
                    image_data['image'].save(img_bytes, format='JPEG', quality=95)
                    img_bytes.seek(0)
                    
                    # Add to ZIP
                    zipf.writestr(image_data['filename'], img_bytes.getvalue())
                
                # Add project info
                if self.current_project:
                    project_info = f"""Architecture Project Export
                    
Command: {self.current_project['command']}
Style: {self.current_project['style']}
Materials: {self.current_project['material']}
Resolution: {self.current_project['resolution']}
Generated: {len(self.generated_images)} views

Views Generated:
{chr(10).join([f"- {img['view_angle']}" for img in self.generated_images])}
"""
                    zipf.writestr("project_info.txt", project_info)
            
            self.show_popup("Success", f"Images exported to {zip_filename}")
            
        except Exception as e:
            self.show_popup("Error", f"Failed to export: {str(e)}")
    
    def stop_generation(self, instance):
        if self.is_generating:
            self.is_generating = False
            self.current_label.text = "Stopping..."
    
    def clear_all(self, instance):
        self.generated_images = []
        self.preview_grid.clear_widgets()
        self.command_input.text = ""
        self.progress_bar.value = 0
        self.generated_label.text = "0/6"
        self.current_label.text = "Ready"
        self.current_project = None
    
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
    ArchitectureGeneratorApp().run()