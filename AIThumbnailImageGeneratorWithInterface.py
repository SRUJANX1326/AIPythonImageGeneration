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
from kivy.uix.checkbox import CheckBox
from kivy.clock import Clock
from kivy.uix.image import Image as KivyImage
from kivy.core.window import Window
from kivy.utils import get_color_from_hex
from kivy.properties import StringProperty, BooleanProperty, NumericProperty

import requests
import os
import threading
import time
from io import BytesIO
from PIL import Image, ImageStat
import tempfile
import cv2
import numpy as np

kivy.require('2.0.0')

class SmartThumbnailAnalyzer:
    """Analyzes thumbnails for engagement potential"""
    
    def __init__(self):
        self.analysis_results = {}
    
    def analyze_thumbnail(self, pil_image):
        """Comprehensive thumbnail analysis"""
        try:
            analysis = {
                'overall_score': 0,
                'color_score': 0,
                'contrast_score': 0,
                'composition_score': 0,
                'text_readability': 0,
                'recommendations': []
            }
            
            # Convert to numpy array for analysis
            img_array = np.array(pil_image)
            
            # Color analysis
            analysis['color_score'] = self._analyze_colors(img_array)
            
            # Contrast analysis
            analysis['contrast_score'] = self._analyze_contrast(pil_image)
            
            # Composition analysis
            analysis['composition_score'] = self._analyze_composition(img_array)
            
            # Text readability
            analysis['text_readability'] = self._analyze_text_areas(img_array)
            
            # Calculate overall score
            analysis['overall_score'] = (
                analysis['color_score'] * 0.3 +
                analysis['contrast_score'] * 0.3 +
                analysis['composition_score'] * 0.2 +
                analysis['text_readability'] * 0.2
            )
            
            # Generate recommendations
            analysis['recommendations'] = self._generate_recommendations(analysis)
            
            return analysis
        except Exception as e:
            print(f"Analysis error: {e}")
            return {'overall_score': 50, 'recommendations': ['Analysis failed - thumbnail may still be good!']}
    
    def _analyze_colors(self, img_array):
        """Analyze color vibrancy and distribution"""
        try:
            hsv = cv2.cvtColor(img_array, cv2.COLOR_RGB2HSV)
            saturation = hsv[:, :, 1]
            avg_saturation = np.mean(saturation)
            color_score = min(100, (avg_saturation / 255) * 100 + 20)
            return color_score
        except:
            return 50
    
    def _analyze_contrast(self, pil_image):
        """Analyze image contrast"""
        try:
            gray = pil_image.convert('L')
            stat = ImageStat.Stat(gray)
            contrast = stat.stddev[0] / stat.mean[0] if stat.mean[0] > 0 else 0
            contrast_score = min(100, contrast * 200)
            return contrast_score
        except:
            return 50
    
    def _analyze_composition(self, img_array):
        """Basic composition analysis"""
        try:
            height, width = img_array.shape[:2]
            third_h, third_w = height // 3, width // 3
            
            areas = [
                img_array[third_h:2*third_h, third_w:2*third_w],  # Center
                img_array[0:third_h, 0:third_w],  # Top-left
                img_array[0:third_h, 2*third_w:width],  # Top-right
                img_array[2*third_h:height, 0:third_w],  # Bottom-left
                img_array[2*third_h:height, 2*third_w:width]  # Bottom-right
            ]
            
            variances = [np.var(area) for area in areas]
            composition_score = min(100, (np.mean(variances) / 10000) * 100)
            return composition_score
        except:
            return 50
    
    def _analyze_text_areas(self, img_array):
        """Analyze potential text readability areas"""
        try:
            gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
            edges = cv2.Canny(gray, 50, 150)
            text_friendly_score = (np.sum(edges > 0) / edges.size) * 100
            return min(100, text_friendly_score * 2)
        except:
            return 50
    
    def _generate_recommendations(self, analysis):
        """Generate actionable recommendations"""
        recommendations = []
        
        if analysis['color_score'] < 60:
            recommendations.append("💡 Try more vibrant colors for better engagement")
        if analysis['contrast_score'] < 50:
            recommendations.append("🎨 Increase contrast between elements")
        if analysis['text_readability'] < 40:
            recommendations.append("📝 Consider better contrast for text areas")
        if analysis['composition_score'] < 50:
            recommendations.append("📐 Try repositioning key elements using rule of thirds")
        if analysis['overall_score'] > 80:
            recommendations.append("✅ Excellent thumbnail! High engagement potential")
        elif analysis['overall_score'] > 60:
            recommendations.append("👍 Good thumbnail with room for improvement")
        else:
            recommendations.append("🔄 Consider regenerating with different settings")
        
        return recommendations

class QuickExportManager:
    """Manages quick export presets"""
    
    def __init__(self):
        self.export_presets = {
            "YouTube Standard": {"width": 1280, "height": 720, "format": "JPG", "quality": 95},
            "YouTube HD": {"width": 1920, "height": 1080, "format": "JPG", "quality": 95},
            "Instagram Square": {"width": 1080, "height": 1080, "format": "JPG", "quality": 90},
            "Facebook Cover": {"width": 1200, "height": 630, "format": "JPG", "quality": 90},
            "Twitter Header": {"width": 1500, "height": 500, "format": "JPG", "quality": 90},
            "LinkedIn Post": {"width": 1200, "height": 627, "format": "PNG", "quality": 95}
        }
    
    def export_thumbnail(self, thumbnail, preset_name, filename_prefix="thumbnail"):
        """Export thumbnail with preset"""
        if preset_name not in self.export_presets:
            return None
        
        preset = self.export_presets[preset_name]
        try:
            resized = thumbnail.resize((preset["width"], preset["height"]), Image.Resampling.LANCZOS)
            timestamp = int(time.time())
            filename = f"{filename_prefix}_{preset_name.lower().replace(' ', '_')}_{timestamp}.{preset['format'].lower()}"
            
            if preset["format"] == "JPG":
                resized.save(filename, "JPEG", quality=preset["quality"], optimize=True)
            else:
                resized.save(filename, preset["format"], optimize=True)
            
            return filename
        except Exception as e:
            print(f"Export error: {e}")
            return None
    
    def batch_export(self, thumbnails, preset_names, filename_prefix="thumbnail"):
        """Export multiple thumbnails in multiple formats"""
        exported_files = []
        for i, thumbnail in enumerate(thumbnails):
            if thumbnail is None:
                continue
            for preset_name in preset_names:
                filename = self.export_thumbnail(
                    thumbnail,
                    preset_name,
                    f"{filename_prefix}_{i+1}"
                )
                if filename:
                    exported_files.append(filename)
        return exported_files

class ThumbnailItem(BoxLayout):
    def __init__(self, thumbnail_index=0, on_select=None, **kwargs):
        super().__init__(**kwargs)
        self.orientation = 'vertical'
        self.spacing = 5
        self.thumbnail_index = thumbnail_index
        self.on_select = on_select
        self.is_selected = False
        self.pil_image = None
        self.analysis_data = None
        
        # Image container
        self.image_widget = KivyImage(
            source='',
            size_hint=(1, 0.7),
            allow_stretch=True,
            keep_ratio=True
        )
        
        self.placeholder = Label(
            text=f"Thumbnail {thumbnail_index + 1}\nReady",
            font_size='12sp',
            color=get_color_from_hex('#757575'),
            size_hint=(1, 0.7),
            halign='center',
            valign='middle'
        )
        
        self.placeholder.text_size = (None, None)
        self.add_widget(self.placeholder)
        
        # Controls layout
        controls = BoxLayout(
            orientation='horizontal',
            size_hint=(1, 0.3),
            spacing=2
        )
        
        # Select button
        self.select_btn = Button(
            text="Select",
            size_hint=(0.5, 1),
            background_color=get_color_from_hex('#2196F3'),
            color=get_color_from_hex('#ffffff'),
            font_size='9sp'
        )
        self.select_btn.bind(on_press=self.select_thumbnail)
        controls.add_widget(self.select_btn)
        
        # Analyze button
        self.analyze_btn = Button(
            text="Analyze",
            size_hint=(0.5, 1),
            background_color=get_color_from_hex('#FF9800'),
            color=get_color_from_hex('#ffffff'),
            font_size='9sp'
        )
        self.analyze_btn.bind(on_press=self.analyze_thumbnail)
        controls.add_widget(self.analyze_btn)
        
        self.add_widget(controls)
    
    def select_thumbnail(self, instance):
        if self.on_select and self.pil_image:
            self.on_select(self.thumbnail_index, self.pil_image)
    
    def analyze_thumbnail(self, instance):
        if self.pil_image:
            analyzer = SmartThumbnailAnalyzer()
            self.analysis_data = analyzer.analyze_thumbnail(self.pil_image)
            self.show_analysis_popup()
    
    def show_analysis_popup(self):
        if not self.analysis_data:
            return
        
        content = BoxLayout(orientation='vertical', spacing=10, padding=20)
        
        # Score display
        score_label = Label(
            text=f"Overall Score: {self.analysis_data['overall_score']:.1f}/100",
            font_size='18sp',
            bold=True,
            color=get_color_from_hex('#333333'),
            size_hint_y=None,
            height=40
        )
        content.add_widget(score_label)
        
        # Recommendations
        rec_scroll = ScrollView(size_hint_y=0.7)
        rec_layout = BoxLayout(orientation='vertical', size_hint_y=None, spacing=5)
        rec_layout.bind(minimum_height=rec_layout.setter('height'))
        
        for rec in self.analysis_data['recommendations']:
            rec_label = Label(
                text=rec,
                text_size=(350, None),
                halign='left',
                font_size='12sp',
                color=get_color_from_hex('#666666'),
                size_hint_y=None,
                height=30
            )
            rec_layout.add_widget(rec_label)
        
        rec_scroll.add_widget(rec_layout)
        content.add_widget(rec_scroll)
        
        # Close button
        close_btn = Button(
            text="Close",
            size_hint_y=None,
            height=50,
            background_color=get_color_from_hex('#4CAF50')
        )
        content.add_widget(close_btn)
        
        popup = Popup(
            title=f"Analysis: Thumbnail {self.thumbnail_index + 1}",
            content=content,
            size_hint=(None, None),
            size=(400, 500)
        )
        
        close_btn.bind(on_press=popup.dismiss)
        popup.open()
    
    def set_selected(self, selected):
        self.is_selected = selected
        if selected:
            self.select_btn.text = "✓ Selected"
            self.select_btn.background_color = get_color_from_hex('#4CAF50')
        else:
            self.select_btn.text = "Select"
            self.select_btn.background_color = get_color_from_hex('#2196F3')
    
    def update_thumbnail(self, pil_image):
        try:
            self.pil_image = pil_image
            img_bytes = BytesIO()
            pil_image.save(img_bytes, format='PNG')
            img_bytes.seek(0)
            
            with tempfile.NamedTemporaryFile(delete=False, suffix='.png') as temp_file:
                temp_file.write(img_bytes.getvalue())
                temp_file_path = temp_file.name
            
            if self.placeholder in self.children:
                self.remove_widget(self.placeholder)
            
            if self.image_widget not in self.children:
                self.add_widget(self.image_widget, index=1)
            
            self.image_widget.source = temp_file_path
            self.image_widget.reload()
            
            Clock.schedule_once(lambda dt: self.cleanup_temp_file(temp_file_path), 2.0)
        except Exception as e:
            print(f"Error updating thumbnail {self.thumbnail_index}: {str(e)}")
    
    def cleanup_temp_file(self, filepath):
        try:
            if os.path.exists(filepath):
                os.unlink(filepath)
        except:
            pass
    
    def clear_thumbnail(self):
        self.pil_image = None
        self.analysis_data = None
        
        if self.image_widget in self.children:
            self.remove_widget(self.image_widget)
        
        if self.placeholder not in self.children:
            self.placeholder.text = f"Thumbnail {self.thumbnail_index + 1}\nReady"
            self.add_widget(self.placeholder, index=0)
        
        self.set_selected(False)

class YouTubeThumbnailGenerator:
    def __init__(self):
        self.base_url = "https://image.pollinations.ai/prompt/"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        
        # **EXPANDED 20+ TOP YOUTUBER STYLING TEMPLATES**
        self.top_youtuber_templates = {
            "MrBeast Style": {
                "category": "Entertainment",
                "prompt": "MrBeast style, extreme challenge, bright colors, shocked face expression, money graphics, epic scale, dramatic lighting, bold text overlay, viral content, high energy"
            },
            "Gaming Style": {
                "category": "Gaming",
                "prompt": "gaming style, game screenshot, player reaction, vibrant neon colors, dynamic composition, esports theme, RGB lighting, controller graphics"
            },
            "Animation Style": {
                "category": "Entertainment",
                "prompt": "animation style, cartoon characters, vibrant colors, glowing effects, playful and fun, clean lines, animated graphics, bright background"
            },
            "PewDiePie Style": {
                "category": "Gaming",
                "prompt": "PewDiePie style, gaming thumbnail, surprised face, colorful background, gaming elements, playful design, red and black colors, Swedish flag"
            },
            "Tech Review Style": {
                "category": "Education",
                "prompt": "tech review style, gadget showcase, modern design, product photography, clean background, technology focus, sleek graphics, product shots"
            },
            "Lifestyle Vlog Style": {
                "category": "Vlogs",
                "prompt": "lifestyle vlogger style, daily life, aesthetic photography, soft colors, minimalist design, natural lighting, cozy atmosphere"
            },
            "Food Channel Style": {
                "category": "Entertainment",
                "prompt": "food channel style, delicious food close-up, vibrant colors, inviting imagery, soft pastel tones, appetizing presentation, kitchen background"
            },
            "Makeup Tutorial Style": {
                "category": "How-to/Tutorials",
                "prompt": "makeup tutorial style, beauty close-up, soft lighting, professional look, clean background, cosmetics, before/after comparison"
            },
            "Fitness Trainer Style": {
                "category": "How-to/Tutorials",
                "prompt": "fitness trainer style, dynamic pose, bright colors, motivational text, high contrast, gym equipment, athletic wear, energy"
            },
            "Travel Vlog Style": {
                "category": "Vlogs",
                "prompt": "travel vlog style, scenic backgrounds, adventure, soft lighting, natural colors, wanderlust, exotic locations, passport graphics"
            },
            "Comedy Channel Style": {
                "category": "Entertainment",
                "prompt": "comedy channel style, funny faces, bright colors, bold text, energetic vibe, laughing expressions, humor graphics, meme elements"
            },
            "News Channel Style": {
                "category": "Education",
                "prompt": "news channel style, professional, clean graphics, headline text, serious tone, breaking news, bold typography, red and blue colors"
            },
            "Music Channel Style": {
                "category": "Music",
                "prompt": "music channel style, sound waves, bright neon colors, concert lights, energetic, musical notes, DJ equipment, stage lighting"
            },
            "DIY Crafts Style": {
                "category": "How-to/Tutorials",
                "prompt": "DIY crafts style, handmade, pastel colors, soft lighting, creative tools, crafting supplies, step-by-step visuals, artistic"
            },
            "Science Channel Style": {
                "category": "Education",
                "prompt": "science channel style, experiments, clean design, modern technology, bright colors, laboratory equipment, molecular graphics"
            },
            "Movie Review Style": {
                "category": "Entertainment",
                "prompt": "movie review style, cinematic, bold text, dramatic lighting, film reel, movie posters, cinema atmosphere, critic graphics"
            },
            "Unboxing Style": {
                "category": "How-to/Tutorials",
                "prompt": "unboxing style, product display, clean background, bright lighting, excitement, packaging, surprise elements, hands unwrapping"
            },
            "Educational Kids Style": {
                "category": "Education",
                "prompt": "educational kids style, bright colors, cartoon characters, playful, engaging, learning graphics, colorful alphabet, fun illustrations"
            },
            "Motivation Speaker Style": {
                "category": "Vlogs",
                "prompt": "motivation speaker style, dynamic pose, bright colors, inspirational text, success graphics, determined expression, uplifting theme"
            },
            "Art Channel Style": {
                "category": "Entertainment",
                "prompt": "art channel style, painting, soft lighting, pastel color palette, creative, artistic brushes, canvas, colorful paint splatters"
            },
            "Horror/Mystery Style": {
                "category": "Entertainment",
                "prompt": "horror mystery style, dark atmospheric, red and black colors, scary elements, mysterious shadows, thriller theme, dramatic contrast"
            },
            "Car Review Style": {
                "category": "Education",
                "prompt": "car review style, automotive photography, sleek car shots, modern design, speed graphics, automotive colors, road background"
            },
            "Finance/Business Style": {
                "category": "Education",
                "prompt": "finance business style, professional, money graphics, charts, success imagery, corporate colors, stock market elements, growth arrows"
            },
            "Reaction Channel Style": {
                "category": "Entertainment",
                "prompt": "reaction channel style, shocked expressions, split screen layout, bright colors, surprised face, multiple emotions, reaction graphics"
            },
            "ASMR Style": {
                "category": "Entertainment",
                "prompt": "ASMR style, soft colors, calming atmosphere, gentle lighting, relaxing theme, pastel tones, peaceful imagery, zen elements"
            }
        }
        
        self.categories = {
            "Gaming": {"keywords": "gaming thumbnail, youtube gaming, esports, game screenshot, gaming setup, neon lights"},
            "Entertainment": {"keywords": "entertainment thumbnail, youtube entertainment, colorful, fun, exciting"},
            "Music": {"keywords": "music thumbnail, youtube music, sound waves, musical notes, studio"},
            "Education": {"keywords": "educational thumbnail, learning, books, classroom, academic"},
            "How-to/Tutorials": {"keywords": "tutorial thumbnail, how to, step by step, guide, tools, DIY"},
            "Vlogs": {"keywords": "vlog thumbnail, lifestyle, daily life, personal, authentic, casual"}
        }
        
        self.variations = [
            "variation 1, primary composition",
            "variation 2, alternative color scheme",
            "variation 3, different lighting setup",
            "variation 4, alternate typography placement",
            "variation 5, modified background style",
            "variation 6, unique artistic approach"
        ]
    
    def generate_multiple_thumbnails(self, category, title, custom_prompt="", width=1280, height=720, count=6):
        thumbnails = []
        for i in range(count):
            try:
                variation_prompt = self.variations[i] if i < len(self.variations) else f"variation {i+1}, unique style"
                thumbnail = self.generate_thumbnail(category, title, f"{custom_prompt}, {variation_prompt}", width, height, seed_offset=i*100)
                thumbnails.append(thumbnail)
                time.sleep(0.5)
            except Exception as e:
                print(f"Error generating thumbnail {i+1}: {str(e)}")
                thumbnails.append(None)
        return thumbnails
    
    def generate_thumbnail(self, category, title, custom_prompt="", width=1280, height=720, seed_offset=0):
        try:
            category_data = self.categories.get(category, self.categories["Entertainment"])
            
            base_prompt = f"YouTube thumbnail design, professional thumbnail, {category_data['keywords']}"
            
            if title:
                base_prompt += f", bold title text '{title}', readable typography"
            
            if custom_prompt:
                base_prompt += f", {custom_prompt}"
            
            base_prompt += f", {width}x{height} aspect ratio, high quality, eye-catching, clickable, thumbnail optimized, vibrant colors, sharp details"
            
            clean_prompt = base_prompt.strip().replace(' ', '%20').replace('#', '%23').replace('&', '%26')
            seed = int(time.time()) + seed_offset
            
            url = f"{self.base_url}{clean_prompt}?width={width}&height={height}&nologo=true&enhance=true&model=turbo&seed={seed}"
            
            response = self.session.get(url, timeout=120)
            response.raise_for_status()
            
            if len(response.content) < 1000:
                return None
            
            image = Image.open(BytesIO(response.content))
            
            if image.size[0] < 100 or image.size[1] < 100:
                return None
            
            image = image.resize((width, height), Image.Resampling.LANCZOS)
            return image
        
        except Exception as e:
            print(f"Error generating thumbnail: {str(e)}")
            return None

class YouTubeThumbnailApp(App):
    # Properties for reactive UI
    status_message = StringProperty("Ready to generate thumbnails")
    generation_progress = NumericProperty(0)
    is_generating = BooleanProperty(False)
    selected_thumbnail_text = StringProperty("None selected")
    
    def build(self):
        Window.clearcolor = get_color_from_hex('#e8f5e8')
        self.title = "AI YouTube Thumbnail Generator - Pro Templates"
        
        self.generator = YouTubeThumbnailGenerator()
        self.analyzer = SmartThumbnailAnalyzer()
        self.export_manager = QuickExportManager()
        
        self.generated_thumbnails = []
        self.current_thumbnail = None
        self.selected_thumbnail_index = None
        self.generation_thread = None
        
        # Main container
        main_layout = BoxLayout(
            orientation='vertical',
            padding=20,
            spacing=15
        )
        
        # Header
        header = self.create_header()
        main_layout.add_widget(header)
        
        # Content area
        content_layout = BoxLayout(
            orientation='horizontal',
            spacing=20,
            size_hint=(1, 0.8)
        )
        
        # Left panel - controls
        controls_panel = self.create_controls_panel()
        content_layout.add_widget(controls_panel)
        
        # Right panel - thumbnails preview
        preview_panel = self.create_preview_panel()
        content_layout.add_widget(preview_panel)
        
        main_layout.add_widget(content_layout)
        
        # Status bar
        status_bar = self.create_status_bar()
        main_layout.add_widget(status_bar)
        
        return main_layout
    
    def create_header(self):
        header = BoxLayout(
            orientation='horizontal',
            size_hint=(1, None),
            height=60,
            spacing=10
        )
        
        title_label = Label(
            text="🎬 AI YouTube Thumbnail Generator - Pro Templates",
            font_size='22sp',
            bold=True,
            color=get_color_from_hex('#2E7D32'),
            size_hint=(0.6, 1),
            halign='left'
        )
        title_label.text_size = (None, None)
        header.add_widget(title_label)
        
        # Action buttons
        button_layout = BoxLayout(
            orientation='horizontal',
            size_hint=(0.4, 1),
            spacing=10
        )
        
        self.save_btn = Button(
            text="💾 Save Selected",
            background_color=get_color_from_hex('#4CAF50'),
            color=get_color_from_hex('#ffffff'),
            font_size='12sp'
        )
        self.save_btn.bind(on_press=self.save_thumbnail)
        
        self.quick_export_btn = Button(
            text="⚡ Quick Export",
            background_color=get_color_from_hex('#FF9800'),
            color=get_color_from_hex('#ffffff'),
            font_size='12sp'
        )
        self.quick_export_btn.bind(on_press=self.show_quick_export)
        
        self.batch_export_btn = Button(
            text="📦 Batch Export",
            background_color=get_color_from_hex('#2196F3'),
            color=get_color_from_hex('#ffffff'),
            font_size='12sp'
        )
        self.batch_export_btn.bind(on_press=self.show_batch_export)
        
        button_layout.add_widget(self.save_btn)
        button_layout.add_widget(self.quick_export_btn)
        button_layout.add_widget(self.batch_export_btn)
        
        header.add_widget(button_layout)
        return header
    
    def create_controls_panel(self):
        scroll = ScrollView(size_hint=(0.3, 1))
        controls = BoxLayout(
            orientation='vertical',
            size_hint_y=None,
            spacing=15,
            padding=10
        )
        controls.bind(minimum_height=controls.setter('height'))
        
        # **EXPANDED TEMPLATES SECTION**
        templates_label = Label(
            text="🎨 YouTube Style Templates:",
            font_size='16sp',
            bold=True,
            color=get_color_from_hex('#2E7D32'),
            size_hint_y=None,
            height=40,
            halign='left'
        )
        templates_label.text_size = (None, None)
        controls.add_widget(templates_label)
        
        # Scrollable template buttons
        template_scroll = ScrollView(size_hint_y=None, height=200)
        template_layout = BoxLayout(
            orientation='vertical',
            size_hint_y=None,
            spacing=5,
            padding=5
        )
        template_layout.bind(minimum_height=template_layout.setter('height'))
        
        # **CREATE TEMPLATE BUTTONS FOR ALL 25 STYLES**
        template_colors = [
            '#E91E63', '#9C27B0', '#673AB7', '#3F51B5', '#2196F3',
            '#00BCD4', '#009688', '#4CAF50', '#8BC34A', '#CDDC39',
            '#FFEB3B', '#FFC107', '#FF9800', '#FF5722', '#795548',
            '#607D8B', '#F44336', '#E91E63', '#9C27B0', '#673AB7',
            '#3F51B5', '#2196F3', '#00BCD4', '#009688', '#4CAF50'
        ]
        
        for i, (template_name, template_data) in enumerate(self.generator.top_youtuber_templates.items()):
            color = template_colors[i % len(template_colors)]
            template_btn = Button(
                text=f"✨ {template_name}",
                size_hint_y=None,
                height=35,
                background_color=get_color_from_hex(color),
                color=get_color_from_hex('#ffffff'),
                font_size='10sp'
            )
            template_btn.bind(on_press=lambda x, name=template_name: self.apply_template(name))
            template_layout.add_widget(template_btn)
        
        template_scroll.add_widget(template_layout)
        controls.add_widget(template_scroll)
        
        # Video title input
        title_label = Label(
            text="Video Title:",
            font_size='14sp',
            bold=True,
            color=get_color_from_hex('#333333'),
            size_hint_y=None,
            height=30,
            halign='left'
        )
        title_label.text_size = (None, None)
        controls.add_widget(title_label)
        
        self.title_input = TextInput(
            hint_text="Enter your video title...",
            multiline=False,
            size_hint_y=None,
            height=40,
            background_color=get_color_from_hex('#ffffff'),
            foreground_color=get_color_from_hex('#333333'),
            font_size='12sp'
        )
        controls.add_widget(self.title_input)
        
        # Category selection
        category_label = Label(
            text="Category:",
            font_size='14sp',
            bold=True,
            color=get_color_from_hex('#333333'),
            size_hint_y=None,
            height=30,
            halign='left'
        )
        category_label.text_size = (None, None)
        controls.add_widget(category_label)
        
        self.category_spinner = Spinner(
            text='Gaming',
            values=list(self.generator.categories.keys()),
            size_hint_y=None,
            height=40,
            background_color=get_color_from_hex('#ffffff')
        )
        controls.add_widget(self.category_spinner)
        
        # Custom prompt
        prompt_label = Label(
            text="Additional Description:",
            font_size='14sp',
            bold=True,
            color=get_color_from_hex('#333333'),
            size_hint_y=None,
            height=30,
            halign='left'
        )
        prompt_label.text_size = (None, None)
        controls.add_widget(prompt_label)
        
        self.custom_prompt_input = TextInput(
            hint_text="Optional: describe specific elements...",
            multiline=True,
            size_hint_y=None,
            height=60,
            background_color=get_color_from_hex('#ffffff'),
            foreground_color=get_color_from_hex('#333333'),
            font_size='11sp'
        )
        controls.add_widget(self.custom_prompt_input)
        
        # Resolution selection
        resolution_label = Label(
            text="Resolution:",
            font_size='14sp',
            bold=True,
            color=get_color_from_hex('#333333'),
            size_hint_y=None,
            height=30,
            halign='left'
        )
        resolution_label.text_size = (None, None)
        controls.add_widget(resolution_label)
        
        self.resolution_spinner = Spinner(
            text='YouTube Standard (1280x720)',
            values=['YouTube Standard (1280x720)', 'YouTube HD (1920x1080)', 'Square (1080x1080)'],
            size_hint_y=None,
            height=40,
            background_color=get_color_from_hex('#ffffff')
        )
        controls.add_widget(self.resolution_spinner)
        
        # Generate button
        self.generate_btn = Button(
            text="🚀 Generate 6 Thumbnails",
            size_hint_y=None,
            height=50,
            background_color=get_color_from_hex('#FF5722'),
            color=get_color_from_hex('#ffffff'),
            font_size='14sp',
            bold=True
        )
        self.generate_btn.bind(on_press=self.start_generation)
        controls.add_widget(self.generate_btn)
        
        # Clear button
        clear_btn = Button(
            text="🗑️ Clear All",
            size_hint_y=None,
            height=40,
            background_color=get_color_from_hex('#757575'),
            color=get_color_from_hex('#ffffff'),
            font_size='12sp'
        )
        clear_btn.bind(on_press=self.clear_all)
        controls.add_widget(clear_btn)
        
        scroll.add_widget(controls)
        return scroll
    
    def create_preview_panel(self):
        preview_layout = BoxLayout(
            orientation='vertical',
            size_hint=(0.7, 1),
            spacing=10
        )
        
        # Preview header with analyzer button
        header_layout = BoxLayout(
            orientation='horizontal',
            size_hint_y=None,
            height=40,
            spacing=10
        )
        
        preview_header = Label(
            text="📸 Generated Thumbnails (6 Variations)",
            font_size='16sp',
            bold=True,
            color=get_color_from_hex('#333333'),
            halign='center'
        )
        preview_header.text_size = (None, None)
        header_layout.add_widget(preview_header)
        
        # Analyze all button
        self.analyze_all_btn = Button(
            text="🧠 Analyze All",
            size_hint_x=None,
            width=120,
            background_color=get_color_from_hex('#FF9800'),
            color=get_color_from_hex('#ffffff'),
            font_size='11sp'
        )
        self.analyze_all_btn.bind(on_press=self.analyze_all_thumbnails)
        header_layout.add_widget(self.analyze_all_btn)
        
        preview_layout.add_widget(header_layout)
        
        # Thumbnails grid
        thumbnails_scroll = ScrollView()
        self.thumbnails_grid = GridLayout(
            cols=3,
            rows=2,
            spacing=10,
            size_hint_y=None,
            padding=10
        )
        self.thumbnails_grid.bind(minimum_height=self.thumbnails_grid.setter('height'))
        
        # Create thumbnail items
        self.thumbnail_items = []
        for i in range(6):
            thumbnail_item = ThumbnailItem(
                thumbnail_index=i,
                on_select=self.select_thumbnail,
                size_hint_y=None,
                height=220
            )
            self.thumbnail_items.append(thumbnail_item)
            self.thumbnails_grid.add_widget(thumbnail_item)
        
        thumbnails_scroll.add_widget(self.thumbnails_grid)
        preview_layout.add_widget(thumbnails_scroll)
        
        return preview_layout
    
    def create_status_bar(self):
        status_layout = BoxLayout(
            orientation='horizontal',
            size_hint=(1, None),
            height=50,
            spacing=20,
            padding=[10, 5]
        )
        
        # Status message
        self.status_label = Label(
            text=self.status_message,
            font_size='12sp',
            color=get_color_from_hex('#666666'),
            size_hint=(0.4, 1),
            halign='left'
        )
        self.status_label.text_size = (None, None)
        status_layout.add_widget(self.status_label)
        
        # Progress bar
        self.progress_bar = ProgressBar(
            max=100,
            value=self.generation_progress,
            size_hint=(0.3, 1)
        )
        status_layout.add_widget(self.progress_bar)
        
        # Selected thumbnail info
        self.selected_label = Label(
            text=f"Selected: {self.selected_thumbnail_text}",
            font_size='12sp',
            color=get_color_from_hex('#666666'),
            size_hint=(0.3, 1),
            halign='right'
        )
        self.selected_label.text_size = (None, None)
        status_layout.add_widget(self.selected_label)
        
        return status_layout
    
    # **NEW TEMPLATE APPLICATION METHOD**
    def apply_template(self, template_name):
        """Apply a YouTube style template"""
        if template_name in self.generator.top_youtuber_templates:
            template_data = self.generator.top_youtuber_templates[template_name]
            
            # Set category
            self.category_spinner.text = template_data["category"]
            
            # Set custom prompt with template style
            self.custom_prompt_input.text = template_data["prompt"]
            
            # Show confirmation
            self.show_popup("Template Applied", f"'{template_name}' template applied successfully!\n\nThis will generate thumbnails with the distinctive style of this YouTube channel type.")
    
    def analyze_all_thumbnails(self, instance):
        """Analyze all generated thumbnails"""
        if not any(self.generated_thumbnails):
            self.show_popup("No Thumbnails", "Generate thumbnails first!")
            return
        
        analysis_results = []
        for i, thumbnail in enumerate(self.generated_thumbnails):
            if thumbnail:
                analysis = self.analyzer.analyze_thumbnail(thumbnail)
                analysis_results.append((i + 1, analysis))
        
        self.show_analysis_summary(analysis_results)
    
    def show_analysis_summary(self, analysis_results):
        """Show analysis summary popup"""
        content = BoxLayout(orientation='vertical', spacing=10, padding=20)
        
        title_label = Label(
            text="📊 Thumbnail Analysis Summary",
            font_size='18sp',
            bold=True,
            color=get_color_from_hex('#333333'),
            size_hint_y=None,
            height=40
        )
        content.add_widget(title_label)
        
        # Analysis results
        scroll = ScrollView(size_hint_y=0.8)
        results_layout = BoxLayout(orientation='vertical', size_hint_y=None, spacing=10)
        results_layout.bind(minimum_height=results_layout.setter('height'))
        
        for thumb_num, analysis in analysis_results:
            result_card = BoxLayout(orientation='vertical', size_hint_y=None, height=80, spacing=5)
            
            thumb_label = Label(
                text=f"Thumbnail {thumb_num}: Score {analysis['overall_score']:.1f}/100",
                font_size='14sp',
                bold=True,
                color=get_color_from_hex('#333333'),
                size_hint_y=None,
                height=25,
                halign='left'
            )
            thumb_label.text_size = (400, None)
            
            rec_text = " | ".join(analysis['recommendations'][:2])
            rec_label = Label(
                text=rec_text,
                font_size='11sp',
                color=get_color_from_hex('#666666'),
                size_hint_y=None,
                height=50,
                halign='left',
                text_size=(400, None)
            )
            
            result_card.add_widget(thumb_label)
            result_card.add_widget(rec_label)
            results_layout.add_widget(result_card)
        
        scroll.add_widget(results_layout)
        content.add_widget(scroll)
        
        # Close button
        close_btn = Button(
            text="Close",
            size_hint_y=None,
            height=50,
            background_color=get_color_from_hex('#4CAF50')
        )
        content.add_widget(close_btn)
        
        popup = Popup(
            title="Analysis Results",
            content=content,
            size_hint=(None, None),
            size=(500, 600)
        )
        
        close_btn.bind(on_press=popup.dismiss)
        popup.open()
    
    def show_quick_export(self, instance):
        """Show quick export options"""
        if not self.current_thumbnail:
            self.show_popup("No Selection", "Please select a thumbnail first!")
            return
        
        content = BoxLayout(orientation='vertical', spacing=10, padding=20)
        
        title_label = Label(
            text="⚡ Quick Export Presets",
            font_size='18sp',
            bold=True,
            color=get_color_from_hex('#333333'),
            size_hint_y=None,
            height=40
        )
        content.add_widget(title_label)
        
        # Export preset buttons
        scroll = ScrollView(size_hint_y=0.7)
        presets_layout = BoxLayout(orientation='vertical', size_hint_y=None, spacing=10)
        presets_layout.bind(minimum_height=presets_layout.setter('height'))
        
        for preset_name, preset_data in self.export_manager.export_presets.items():
            preset_btn = Button(
                text=f"{preset_name}\n{preset_data['width']}x{preset_data['height']} {preset_data['format']}",
                size_hint_y=None,
                height=60,
                background_color=get_color_from_hex('#2196F3'),
                color=get_color_from_hex('#ffffff'),
                font_size='12sp'
            )
            preset_btn.bind(on_press=lambda x, p=preset_name: self.quick_export_thumbnail(p))
            presets_layout.add_widget(preset_btn)
        
        scroll.add_widget(presets_layout)
        content.add_widget(scroll)
        
        # Close button
        close_btn = Button(
            text="Close",
            size_hint_y=None,
            height=50,
            background_color=get_color_from_hex('#757575')
        )
        content.add_widget(close_btn)
        
        popup = Popup(
            title="Quick Export",
            content=content,
            size_hint=(None, None),
            size=(400, 500)
        )
        
        close_btn.bind(on_press=popup.dismiss)
        popup.open()
        self.quick_export_popup = popup
    
    def quick_export_thumbnail(self, preset_name):
        """Quick export with preset"""
        try:
            filename = self.export_manager.export_thumbnail(
                self.current_thumbnail,
                preset_name,
                "quick_export"
            )
            
            if filename:
                self.show_popup("Export Success", f"Thumbnail exported as {filename}")
                if hasattr(self, 'quick_export_popup'):
                    self.quick_export_popup.dismiss()
            else:
                self.show_popup("Export Failed", "Failed to export thumbnail")
        except Exception as e:
            self.show_popup("Error", f"Export failed: {str(e)}")
    
    def show_batch_export(self, instance):
        """Show batch export options"""
        if not any(self.generated_thumbnails):
            self.show_popup("No Thumbnails", "Generate thumbnails first!")
            return
        
        content = BoxLayout(orientation='vertical', spacing=10, padding=20)
        
        title_label = Label(
            text="📦 Batch Export Options",
            font_size='18sp',
            bold=True,
            color=get_color_from_hex('#333333'),
            size_hint_y=None,
            height=40
        )
        content.add_widget(title_label)
        
        # Format selection
        format_label = Label(
            text="Select export formats:",
            font_size='14sp',
            color=get_color_from_hex('#666666'),
            size_hint_y=None,
            height=30,
            halign='left'
        )
        format_label.text_size = (None, None)
        content.add_widget(format_label)
        
        # Checkboxes for formats
        self.export_checkboxes = {}
        formats_layout = BoxLayout(orientation='vertical', size_hint_y=None, height=200, spacing=5)
        
        for preset_name in self.export_manager.export_presets.keys():
            checkbox_layout = BoxLayout(orientation='horizontal', size_hint_y=None, height=30)
            checkbox = CheckBox(size_hint_x=None, width=50)
            checkbox.active = True  # Default selected
            self.export_checkboxes[preset_name] = checkbox
            
            label = Label(
                text=preset_name,
                font_size='12sp',
                color=get_color_from_hex('#333333'),
                halign='left'
            )
            label.text_size = (None, None)
            
            checkbox_layout.add_widget(checkbox)
            checkbox_layout.add_widget(label)
            formats_layout.add_widget(checkbox_layout)
        
        content.add_widget(formats_layout)
        
        # Export button
        export_btn = Button(
            text="📦 Export All Thumbnails",
            size_hint_y=None,
            height=50,
            background_color=get_color_from_hex('#4CAF50'),
            color=get_color_from_hex('#ffffff'),
            font_size='14sp',
            bold=True
        )
        export_btn.bind(on_press=self.perform_batch_export)
        content.add_widget(export_btn)
        
        # Close button
        close_btn = Button(
            text="Cancel",
            size_hint_y=None,
            height=40,
            background_color=get_color_from_hex('#757575')
        )
        content.add_widget(close_btn)
        
        popup = Popup(
            title="Batch Export",
            content=content,
            size_hint=(None, None),
            size=(450, 550)
        )
        
        close_btn.bind(on_press=popup.dismiss)
        popup.open()
        self.batch_export_popup = popup
    
    def perform_batch_export(self, instance):
        """Perform batch export"""
        # Get selected formats
        selected_formats = [
            preset for preset, checkbox in self.export_checkboxes.items()
            if checkbox.active
        ]
        
        if not selected_formats:
            self.show_popup("No Formats Selected", "Please select at least one export format!")
            return
        
        try:
            # Filter out None thumbnails
            valid_thumbnails = [t for t in self.generated_thumbnails if t is not None]
            
            exported_files = self.export_manager.batch_export(
                valid_thumbnails,
                selected_formats,
                "batch_export"
            )
            
            if exported_files:
                count = len(exported_files)
                self.show_popup("Batch Export Complete", f"{count} files exported successfully!")
                if hasattr(self, 'batch_export_popup'):
                    self.batch_export_popup.dismiss()
            else:
                self.show_popup("Export Failed", "No files were exported")
        except Exception as e:
            self.show_popup("Error", f"Batch export failed: {str(e)}")
    
    def select_thumbnail(self, index, pil_image):
        # Deselect previous
        if self.selected_thumbnail_index is not None:
            self.thumbnail_items[self.selected_thumbnail_index].set_selected(False)
        
        # Select new
        self.selected_thumbnail_index = index
        self.thumbnail_items[index].set_selected(True)
        self.current_thumbnail = pil_image
        self.selected_thumbnail_text = f"Thumbnail {index + 1}"
        self.selected_label.text = f"Selected: {self.selected_thumbnail_text}"
    
    def start_generation(self, instance):
        if not self.title_input.text.strip() and not self.custom_prompt_input.text.strip():
            self.show_popup("Input Required", "Please enter a video title or select a template!")
            return
        
        if self.is_generating:
            self.show_popup("Generation in Progress", "Please wait for current generation to complete!")
            return
        
        self.is_generating = True
        self.generate_btn.text = "⏳ Generating..."
        self.generate_btn.disabled = True
        self.status_message = "Starting AI generation..."
        self.status_label.text = self.status_message
        self.generation_progress = 10
        self.progress_bar.value = self.generation_progress
        
        # Get resolution
        resolution_text = self.resolution_spinner.text
        if "1920x1080" in resolution_text:
            width, height = 1920, 1080
        elif "1080x1080" in resolution_text:
            width, height = 1080, 1080
        else:
            width, height = 1280, 720
        
        # Start generation thread
        self.generation_thread = threading.Thread(
            target=self.generate_thumbnails_thread,
            args=(width, height)
        )
        self.generation_thread.daemon = True
        self.generation_thread.start()
    
    def generate_thumbnails_thread(self, width, height):
        try:
            title = self.title_input.text.strip()
            category = self.category_spinner.text
            custom_prompt = self.custom_prompt_input.text.strip()
            
            Clock.schedule_once(lambda dt: self.update_progress(20, "AI is creating thumbnails..."), 0)
            
            thumbnails = self.generator.generate_multiple_thumbnails(
                category=category,
                title=title,
                custom_prompt=custom_prompt,
                width=width,
                height=height,
                count=6
            )
            
            self.generated_thumbnails = thumbnails
            
            Clock.schedule_once(lambda dt: self.update_progress(100, "Generation complete!"), 0)
            Clock.schedule_once(lambda dt: self.generation_completed(thumbnails), 0)
        
        except Exception as e:
            print(f"Error in generation thread: {str(e)}")
            Clock.schedule_once(lambda dt: self.show_popup("Error", f"Generation failed: {str(e)}"), 0)
            Clock.schedule_once(self.generation_failed, 0)
    
    def update_progress(self, progress, message):
        self.generation_progress = progress
        self.progress_bar.value = progress
        self.status_message = message
        self.status_label.text = message
    
    def generation_completed(self, thumbnails):
        self.is_generating = False
        self.generate_btn.text = "🚀 Generate 6 Thumbnails"
        self.generate_btn.disabled = False
        
        # Update thumbnail items
        for i, thumbnail in enumerate(thumbnails):
            if thumbnail and i < len(self.thumbnail_items):
                self.thumbnail_items[i].update_thumbnail(thumbnail)
        
        self.show_popup("Success", "6 thumbnail variations generated successfully with pro templates!")
    
    def generation_failed(self, dt):
        self.is_generating = False
        self.generate_btn.text = "🚀 Generate 6 Thumbnails"
        self.generate_btn.disabled = False
        self.status_message = "Generation failed"
        self.status_label.text = self.status_message
        self.generation_progress = 0
        self.progress_bar.value = 0
    
    def save_thumbnail(self, instance):
        if not self.current_thumbnail:
            self.show_popup("No Selection", "Please select a thumbnail to save!")
            return
        
        try:
            filename = f"youtube_thumbnail_{self.selected_thumbnail_index + 1}_{int(time.time())}.jpg"
            self.current_thumbnail.save(filename, quality=95)
            self.show_popup("Saved", f"Thumbnail saved as {filename}")
        except Exception as e:
            self.show_popup("Error", f"Failed to save: {str(e)}")
    
    def clear_all(self, instance):
        # Clear form inputs
        self.title_input.text = ""
        self.custom_prompt_input.text = ""
        
        # Clear thumbnails
        for item in self.thumbnail_items:
            item.clear_thumbnail()
        
        # Reset state
        self.current_thumbnail = None
        self.selected_thumbnail_index = None
        self.generated_thumbnails = []
        self.selected_thumbnail_text = "None selected"
        self.selected_label.text = f"Selected: {self.selected_thumbnail_text}"
        self.status_message = "Ready to generate thumbnails"
        self.status_label.text = self.status_message
        self.generation_progress = 0
        self.progress_bar.value = 0
    
    def show_popup(self, title, message):
        content = BoxLayout(orientation='vertical', spacing=20, padding=30)
        
        message_label = Label(
            text=message,
            text_size=(400, None),
            halign='center',
            valign='middle',
            font_size='14sp',
            color=get_color_from_hex('#333333')
        )
        content.add_widget(message_label)
        
        close_btn = Button(
            text="OK",
            size_hint_y=None,
            height=50,
            background_color=get_color_from_hex('#4CAF50'),
            color=get_color_from_hex('#ffffff')
        )
        content.add_widget(close_btn)
        
        popup = Popup(
            title=title,
            content=content,
            size_hint=(None, None),
            size=(500, 300)
        )
        
        close_btn.bind(on_press=popup.dismiss)
        popup.open()

if __name__ == '__main__':
    YouTubeThumbnailApp().run()
