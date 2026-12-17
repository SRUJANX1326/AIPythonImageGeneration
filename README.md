# AI Python Image Generation 🎨

**A collection of Python desktop applications for generating AI images, creating YouTube thumbnails, and producing images in bulk — with an additional locally-run architecture image generation experiment.**

<p align="center">
  <img src="https://www.python.org/static/community_logos/python-logo-generic.svg" alt="Python logo" width="190"/>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.x-3776AB?logo=python&logoColor=white" alt="Python"/>
  <img src="https://img.shields.io/badge/Kivy-Desktop%20UI-2E8B57" alt="Kivy"/>
  <img src="https://img.shields.io/badge/AI-Pollinations-6C63FF" alt="Pollinations AI"/>
  <img src="https://img.shields.io/badge/Local%20Model-Qwen%20Image-8A2BE2" alt="Qwen"/>
  <img src="https://img.shields.io/badge/Images-Pillow-3776AB" alt="Pillow"/>
  <img src="https://img.shields.io/badge/Status-Experimental-orange" alt="Experimental"/>
</p>

## Overview

**AIPythonImageGeneration** is a set of Kivy-based desktop tools that explore AI-assisted image creation workflows. The applications cover architectural concept visualization, YouTube thumbnail generation, and spreadsheet-driven bulk image generation.

The repository includes both online image-generation workflows powered by the Pollinations image endpoint and a separate local model experiment based on Hugging Face Diffusers and Qwen.

> This is a collection of independent applications, not one unified image-generation service. Each script has its own dependencies and runtime requirements.

## Applications

### 1. AI Architecture Image Generator

<img src="https://images.unsplash.com/photo-1600607687939-ce8a6c25118c?auto=format&fit=crop&w=1200&q=85" alt="Modern architectural visualization example" width="100%"/>

Creates architectural concept images from a text description and configurable design parameters.

**Available controls include:**
- Architectural styles: Modern, Contemporary, Classical, Brutalist, Gothic, Art Deco, Sustainable, and Futuristic.
- Materials: Glass & Steel, Concrete, Brick, Wood, Stone, and Mixed Materials.
- Views: Front Elevation, Side Elevation, Aerial, Perspective, Interior, and Night.
- Image dimensions and multiple generated viewpoints.
- Preview, project saving, and image export workflows.

**Script:** `AIArchitectureImageGeneratorWithInterface.py`

The online version requests images from the Pollinations image endpoint and loads the returned image with Pillow.

### 2. Local AI Architecture Generator (Qwen)

<img src="https://images.unsplash.com/photo-1487958449943-2429e8be8625?auto=format&fit=crop&w=1200&q=85" alt="Architectural building visualization example" width="100%"/>

A locally executed architecture-generation variant using the Hugging Face Diffusers `QwenImageEditPipeline`.

**Highlights:**
- Loads `Qwen/Qwen-Image-Edit` through Diffusers.
- Uses PyTorch with bfloat16 precision.
- Moves the pipeline to CUDA.
- Reuses architecture style, material, and view-angle options.
- Generates and previews architectural concepts locally after the model has been downloaded.

**Script:** `AIArchitectureImageGeneratorWithInterface30gbLocallyRunningVersion.py`

**Hardware note:** This script explicitly uses CUDA and bfloat16. A compatible NVIDIA GPU, supported drivers, PyTorch/CUDA setup, and substantial available memory are required. Despite the filename, actual memory requirements depend on model version, resolution, offloading, and runtime configuration; 30 GB should not be treated as a guaranteed minimum or guarantee of successful execution.

### 3. AI YouTube Thumbnail Generator

<img src="https://images.unsplash.com/photo-1611162616475-46b635cb6868?auto=format&fit=crop&w=1200&q=85" alt="Digital creator and video production workspace" width="100%"/>

Generates multiple YouTube thumbnail concepts from a video title, category, and optional custom prompt.

**Highlights:**
- Category presets for Gaming, Entertainment, Music, Education, How-to/Tutorials, and Vlogs.
- A library of visual style templates for different channel genres.
- Generates multiple variations for a single title.
- Default thumbnail dimensions of 1280 × 720.
- Thumbnail preview and selection.
- Smart thumbnail analysis for color, contrast, composition, and text-area readability.
- Recommendations and quick/batch export tools.

**Script:** `AIThumbnailImageGeneratorWithInterface.py`

The thumbnail generator uses the Pollinations image endpoint. Image analysis uses OpenCV, NumPy, and Pillow.

### 4. Bulk AI Image Generator

<img src="https://images.unsplash.com/photo-1545235617-9465d2a55698?auto=format&fit=crop&w=1200&q=85" alt="Creative digital design workspace" width="100%"/>

Generates images from a list of prompts loaded from an Excel spreadsheet.

**Highlights:**
- Select an Excel workbook from the desktop interface.
- Reads image prompts from the first column.
- Previews the prompt list before generation.
- Generates images sequentially and reports progress.
- Tracks successful and failed generations.
- Supports stopping the generation workflow and downloading generated images.

**Script:** `BulkImageGeneratorWithInterface.py`

The application uses Pandas to read Excel data and the Pollinations image endpoint to generate images.

## Technology stack

| Technology | Purpose |
|---|---|
| Python 3 | Application language |
| Kivy | Desktop graphical interfaces |
| Requests | HTTP requests to the image-generation endpoint |
| Pillow (PIL) | Image loading, processing, preview, and export |
| Pandas | Reading Excel prompt files in the bulk generator |
| OpenCV | Thumbnail image analysis |
| NumPy | Image and pixel analysis |
| PyTorch | Local model inference |
| Hugging Face Diffusers | Loading and running the Qwen image pipeline |
| Pollinations | Online image-generation endpoint |
| CUDA | GPU execution for the local model variant |

## How it works

The online applications construct prompts from user input and settings, request generated image bytes from the Pollinations endpoint, and decode the result with Pillow. The local architecture variant instead loads a Qwen pipeline and performs inference through Diffusers and PyTorch.

```mermaid
flowchart TD
    U[User] --> UI[Kivy Desktop Interface]
    UI --> A{Choose application}
    A --> B[Architecture Generator]
    A --> C[YouTube Thumbnail Generator]
    A --> D[Bulk Image Generator]
    A --> E[Local Qwen Architecture Generator]

    B --> P[Build architecture prompt]
    C --> Q[Build title and style prompt]
    D --> X[Read prompts from Excel]
    P --> R[Pollinations image endpoint]
    Q --> R
    X --> R
    E --> M[Qwen Diffusers Pipeline]
    M --> N[PyTorch and CUDA]

    R --> I[Pillow image decoding]
    N --> I
    I --> V[Preview, analyze, save or export]
```

## Repository structure

```text
AIPythonImageGeneration/
├── AIArchitectureImageGeneratorWithInterface.py
├── AIArchitectureImageGeneratorWithInterface30gbLocallyRunningVersion.py
├── AIThumbnailImageGeneratorWithInterface.py
├── BulkImageGeneratorWithInterface.py
└── README.md
```

## Getting started

### Prerequisites

- Python 3.9+ is a practical starting point; choose versions compatible with the installed Kivy, PyTorch, and Diffusers releases.
- Git.
- Internet connection for the Pollinations-based applications.
- For the local Qwen variant: compatible NVIDIA GPU, CUDA-enabled PyTorch installation, and enough disk space and GPU memory for the model.

### 1. Clone the repository

```bash
git clone https://github.com/SRUJANX1326/AIPythonImageGeneration.git
cd AIPythonImageGeneration
```

### 2. Create and activate a virtual environment

**Windows (PowerShell):**

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

**macOS / Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies for online applications

```bash
python -m pip install --upgrade pip
python -m pip install kivy requests pillow pandas opencv-python numpy openpyxl
```

### 4. Run an application

**Architecture image generator:**

```bash
python AIArchitectureImageGeneratorWithInterface.py
```

**YouTube thumbnail generator:**

```bash
python AIThumbnailImageGeneratorWithInterface.py
```

**Bulk image generator:**

```bash
python BulkImageGeneratorWithInterface.py
```

### 5. Optional: Set up the local Qwen version

The local model script requires a separate, compatible PyTorch/CUDA and Diffusers environment. Install PyTorch according to the official instructions for your operating system and CUDA version, then install the model libraries:

```bash
python -m pip install diffusers transformers accelerate safetensors
```

Install a CUDA-enabled PyTorch build that matches your system using the official [PyTorch installation guide](https://pytorch.org/get-started/locally/). Then run:

```bash
python AIArchitectureImageGeneratorWithInterface30gbLocallyRunningVersion.py
```

The script downloads/loads the model `Qwen/Qwen-Image-Edit` from Hugging Face. Model access, disk space, GPU compatibility, and memory availability can affect startup and generation.

## Example workflow

1. Launch the application you want to use.
2. Enter a descriptive prompt or load an Excel file for bulk generation.
3. Choose available style, category, material, view, or image settings.
4. Start generation and monitor the progress indicator.
5. Review the generated images.
6. Save or export the images you want to keep.

## Notes and limitations

- The online scripts depend on a third-party image-generation endpoint. Availability, response times, usage limits, model behavior, and service terms may change.
- No API key is configured in the inspected online scripts; this does not guarantee the remote service will remain unrestricted or available without credentials.
- Generation may take time; the scripts use request timeouts and can return failed results.
- Bulk generation reads prompts from the first Excel column. Prepare the workbook accordingly.
- The local Qwen version is a separate, resource-intensive path and is not required for the online applications.
- The images displayed in this README are illustrative reference images, not screenshots or outputs captured from these applications.
- Generated results can vary between runs even with similar prompts.

## Responsible use

Respect the terms of the image-generation service and the licenses of any local models or datasets. Make sure you have the rights to prompts, reference images, and generated assets used in published or commercial work. Review generated images for accuracy, unwanted artifacts, and potential intellectual-property or likeness concerns before sharing.

## Future improvements

- Add actual application screenshots and generated output samples to a repository `assets/` folder.
- Add a `requirements.txt` or per-application dependency files.
- Add robust prompt encoding, retries, and clearer API error handling.
- Add configuration options for image endpoint/model settings.
- Add unit tests for prompt construction, image validation, and thumbnail analysis.
- Document supported Python, Kivy, PyTorch, and CUDA version combinations.
- Add packaging instructions for Windows, macOS, and Linux.

## Author

**Srujan** — [GitHub @SRUJANX1326](https://github.com/SRUJANX1326)

If you find the project useful, consider starring the repository or contributing suggestions through GitHub issues.

---

<p align="center">
  <i>Turn prompts into visuals — one Python application at a time. ✨</i>
</p>
