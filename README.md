 🌿 Arecanut Disease Detection Using Vision Transformer (ViT)

An AI-powered application that detects potential arecanut diseases from plant images using a Vision Transformer (ViT) model and provides environmental insights and preliminary agricultural recommendations based on local weather and plantation conditions.

## 📌 Project Overview

Arecanut is an important plantation crop, and early identification of visible disease symptoms can help farmers take timely action.

This project combines image-based disease classification with environmental information to provide an initial assessment of arecanut plant health.

The application includes:
- **AI-based disease detection:** Classifies uploaded plant images using a trained Vision Transformer model.
- **Environmental analysis:** Retrieves current weather information for a selected town.
- **Agricultural advisory:** Provides preliminary observations and suggested next steps based on the prediction and selected plantation conditions.
- **Bilingual interface:** Supports English and Kannada.
- **Voice assistant:** Provides a chat interface with browser-based spoken responses, subject to successful local setup.

> **Disclaimer:** This application is a screening tool, not a confirmed diagnosis. Predictions and recommendations should be verified by an agricultural expert.

## ✨ Features

- Upload arecanut images in JPG, JPEG, PNG, or WebP format.
- Predict the class of an uploaded plant image.
- Display the predicted class and model confidence.
- Retrieve weather information using Open-Meteo.
- Consider soil drainage, irrigation, and season.
- Generate contextual observations and recommended next steps.
- Display information in English and Kannada.
- Provide a basic rule-based voice-assistant interface.

## 🦠 Supported Classes

The model is designed to classify nine categories:

| Category | Class label |
|---|---|
| Healthy Leaf | `Healthy_Leaf` |
| Healthy Nut | `Healthy_Nut` |
| Healthy Trunk | `Healthy_Trunk` |
| Mahali / Koleroga | `Mahali_Koleroga` |
| Stem Bleeding | `Stem_bleeding` |
| Bud Borer | `bud borer` |
| Healthy Palm Base | `healthy_foot` |
| Stem Cracking | `stem cracking` |
| Yellow Leaf Disease | `yellow leaf disease` |

## 🛠️ Technology Stack

| Component | Technology |
|---|---|
| Deep learning model | Vision Transformer (ViT) |
| Backend API | Python, FastAPI |
| Frontend | Streamlit |
| Image processing | Pillow |
| HTTP requests | Requests |
| Weather data | Open-Meteo API |
| Version control | Git and GitHub |

## 🏗️ System Architecture

1. The user uploads an arecanut image through the Streamlit interface.
2. The frontend sends the image to the FastAPI prediction endpoint.
3. The backend processes the image and returns the predicted class and confidence.
4. The frontend retrieves weather information for the selected location.
5. Environmental observations and preliminary recommendations are generated.
6. The combined results are displayed to the user.

## 📁 Project Structure

```text
arecanut_disease_detection_project/
├── Backend/
│   ├── main.py
│   ├── requirements.txt
│   └── models/
│       └── vit_base_clean_best.pth
├── frontend/
│   └── app.py
├── uploads/
├── .gitignore
└── README.md
```

The trained model file must be supplied separately if it is excluded from Git.

## ⚙️ Installation and Setup

### Prerequisites

- Python