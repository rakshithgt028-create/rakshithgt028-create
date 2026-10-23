
import requests
import json
import streamlit as st
import streamlit.components.v1 as components
from PIL import Image
from io import BytesIO

API_URL = "http://127.0.0.1:8000/predict"


# Locations are selected from a fixed list to prevent spelling mistakes.
LOCATIONS = [
    "Shivamogga, Karnataka", "Sirsi, Karnataka", "Siddapur, Karnataka",
    "Yellapur, Karnataka", "Sagar, Karnataka", "Thirthahalli, Karnataka",
    "Chikkamagaluru, Karnataka", "Udupi, Karnataka", "Mangaluru, Karnataka",
    "Kundapura, Karnataka", "Puttur, Karnataka", "Madikeri, Karnataka",
    "Hassan, Karnataka", "Mysuru, Karnataka", "Bengaluru, Karnataka",
    "Chamarajanagar, Karnataka", "Kasaragod, Kerala", "Kozhikode, Kerala",
    "Palakkad, Kerala", "Kollam, Kerala", "Other / ಬೇರೆ ಸ್ಥಳ",
]

TRANSLATIONS = {
    "🌿 Arecanut Disease & Environment Advisor": "🌿 ಅಡಿಕೆ ರೋಗ ಮತ್ತು ಪರಿಸರ ಸಲಹೆಗಾರ",
    "Combine an AI image prediction with local weather and plantation conditions to receive a contextual advisory.": "AI ಚಿತ್ರ ಗುರುತಿಸುವಿಕೆ, ಸ್ಥಳೀಯ ಹವಾಮಾನ ಮತ್ತು ತೋಟದ ಪರಿಸ್ಥಿತಿಗಳ ಆಧಾರದ ಮೇಲೆ ಸಲಹೆ ಪಡೆಯಿರಿ.",
    "This is a screening tool, not a confirmed diagnosis. Environmental rules are advisory and have not been trained as a separate disease-risk model.": "ಇದು ಪ್ರಾಥಮಿಕ ಪರಿಶೀಲನಾ ಸಾಧನ ಮಾತ್ರ; ಖಚಿತ ರೋಗನಿರ್ಣಯವಲ್ಲ. ಪರಿಸರ ಸಲಹೆಗಳು ನಿಯಮಾಧಾರಿತವಾಗಿವೆ; ಪ್ರತ್ಯೇಕ ರೋಗ-ಅಪಾಯ ಮಾದರಿಯಿಂದ ತರಬೇತುಗೊಂಡಿಲ್ಲ.",
    "1. Upload the plant image": "1. ಸಸ್ಯದ ಚಿತ್ರವನ್ನು ಅಪ್‌ಲೋಡ್ ಮಾಡಿ",
    "Choose an arecanut image": "ಅಡಿಕೆ ಸಸ್ಯದ ಚಿತ್ರವನ್ನು ಆಯ್ಕೆಮಾಡಿ",
    "Uploaded plant image": "ಅಪ್‌ಲೋಡ್ ಮಾಡಿದ ಸಸ್ಯದ ಚಿತ್ರ",
    "2. Select the plantation environment": "2. ತೋಟದ ಪರಿಸರವನ್ನು ಆಯ್ಕೆಮಾಡಿ",
    "Nearest town or city in India": "ಹತ್ತಿರದ ಪಟ್ಟಣ ಅಥವಾ ನಗರವನ್ನು ಆಯ್ಕೆಮಾಡಿ",
    "Soil drainage": "ಮಣ್ಣಿನ ನೀರು ಹರಿಯುವ ಸ್ಥಿತಿ",
    "Well-drained": "ಉತ್ತಮ ನೀರು ಹರಿವು", "Moderate drainage": "ಮಧ್ಯಮ ನೀರು ಹರಿವು",
    "Poor drainage / waterlogging": "ಕಳಪೆ ನೀರು ಹರಿವು / ನೀರು ನಿಲ್ಲುವಿಕೆ", "Not sure": "ಖಚಿತವಿಲ್ಲ",
    "Irrigation condition": "ನೀರಾವರಿ ಸ್ಥಿತಿ", "Normal irrigation": "ಸಾಮಾನ್ಯ ನೀರಾವರಿ",
    "Excess water / waterlogging": "ಅತಿಯಾದ ನೀರು / ನೀರು ನಿಲ್ಲುವಿಕೆ", "Low water availability": "ನೀರಿನ ಕೊರತೆ",
    "Current season": "ಪ್ರಸ್ತುತ ಋತು", "Monsoon / rainy season": "ಮಳೆಗಾಲ",
    "Post-monsoon": "ಮಳೆಗಾಲದ ನಂತರ", "Summer / dry season": "ಬೇಸಿಗೆ / ಒಣ ಋತು", "Other / unsure": "ಇತರೆ / ಖಚಿತವಿಲ್ಲ",
    "Weather comes from the selected town. If your plantation is far from that town, conditions may differ.": "ಆಯ್ಕೆ ಮಾಡಿದ ಪಟ್ಟಣದ ಹವಾಮಾನವನ್ನು ಬಳಸಲಾಗುತ್ತದೆ. ನಿಮ್ಮ ತೋಟ ದೂರದಲ್ಲಿದ್ದರೆ ಹವಾಮಾನ ಬದಲಾಗಿರಬಹುದು.",
    "3. Analyze image and environment": "3. ಚಿತ್ರ ಮತ್ತು ಪರಿಸರವನ್ನು ವಿಶ್ಲೇಷಿಸಿ",
    "Analyze Plant & Environment": "ಸಸ್ಯ ಮತ್ತು ಪರಿಸರವನ್ನು ವಿಶ್ಲೇಷಿಸಿ",
    "Please upload a plant image first.": "ಮೊದಲು ಸಸ್ಯದ ಚಿತ್ರವನ್ನು ಅಪ್‌ಲೋಡ್ ಮಾಡಿ.",
    "Please select a location.": "ದಯವಿಟ್ಟು ಸ್ಥಳವನ್ನು ಆಯ್ಕೆಮಾಡಿ.",
    "Getting model prediction and environmental data...": "ಮಾದರಿ ಫಲಿತಾಂಶ ಮತ್ತು ಪರಿಸರದ ಮಾಹಿತಿಯನ್ನು ಪಡೆಯಲಾಗುತ್ತಿದೆ...",
    "Cannot connect to FastAPI. Make sure the backend is running at http://127.0.0.1:8000.": "FastAPI ಸಂಪರ್ಕವಾಗುತ್ತಿಲ್ಲ. Backend http://127.0.0.1:8000 ನಲ್ಲಿ ಚಾಲನೆಯಲ್ಲಿದೆಯೇ ಪರಿಶೀಲಿಸಿ.",
    "4. Combined analysis report": "4. ಸಂಯುಕ್ತ ವಿಶ್ಲೇಷಣಾ ವರದಿ",
    "Image-based result": "ಚಿತ್ರದ ಆಧಾರದ ಫಲಿತಾಂಶ", "Predicted class": "ಮುನ್ಸೂಚಿಸಿದ ವರ್ಗ",
    "Model confidence": "ಮಾದರಿಯ ವಿಶ್ವಾಸಮಟ್ಟ", "Classified as healthy": "ಆರೋಗ್ಯಕರವೆಂದು ವರ್ಗೀಕರಿಸಲಾಗಿದೆ",
    "Possible disease or pest condition": "ಸಂಭಾವ್ಯ ರೋಗ ಅಥವಾ ಕೀಟದ ಸ್ಥಿತಿ",
    "Environmental conditions": "ಪರಿಸರದ ಪರಿಸ್ಥಿತಿಗಳು", "Temperature": "ತಾಪಮಾನ",
    "Humidity": "ಆರ್ದ್ರತೆ", "Current precipitation": "ಪ್ರಸ್ತುತ ಮಳೆ ಪ್ರಮಾಣ",
    "Weather location": "ಹವಾಮಾನ ಸ್ಥಳ", "Environmental observations": "ಪರಿಸರದ ಗಮನಾರ್ಹ ಅಂಶಗಳು",
    "Recommended next steps": "ಶಿಫಾರಸು ಮಾಡಿದ ಮುಂದಿನ ಕ್ರಮಗಳು",
    "The image prediction and environmental observations are combined using transparent rules. These rules do not establish causation or provide a validated numerical disease-risk score.": "ಚಿತ್ರದ ಫಲಿತಾಂಶ ಮತ್ತು ಪರಿಸರದ ಗಮನಾರ್ಹ ಅಂಶಗಳನ್ನು ಸ್ಪಷ್ಟ ನಿಯಮಗಳ ಮೂಲಕ ಸಂಯೋಜಿಸಲಾಗಿದೆ. ಈ ನಿಯಮಗಳು ಕಾರಣವನ್ನು ಖಚಿತಪಡಿಸುವುದಿಲ್ಲ ಅಥವಾ ದೃಢೀಕರಿಸಿದ ಸಂಖ್ಯಾತ್ಮಕ ರೋಗ-ಅಪಾಯ ಅಂಕವನ್ನು ನೀಡುವುದಿಲ್ಲ.",
    "For disease-specific management, consult ICAR-CPCRI or your local agricultural extension officer. Do not choose pesticides solely from this automated report.": "ರೋಗ ನಿರ್ವಹಣೆಗೆ ICAR-CPCRI ಅಥವಾ ಸ್ಥಳೀಯ ಕೃಷಿ ವಿಸ್ತರಣಾಧಿಕಾರಿಯನ್ನು ಸಂಪರ್ಕಿಸಿ. ಈ ಸ್ವಯಂಚಾಲಿತ ವರದಿಯ ಆಧಾರದಲ್ಲಿ ಮಾತ್ರ ಕೀಟನಾಶಕವನ್ನು ಆಯ್ಕೆ ಮಾಡಬೇಡಿ.",
    "Leaf classified as healthy": "ಎಲೆ ಆರೋಗ್ಯಕರವೆಂದು ವರ್ಗೀಕರಿಸಲಾಗಿದೆ",
    "Nut classified as healthy": "ಅಡಿಕೆ ಆರೋಗ್ಯಕರವೆಂದು ವರ್ಗೀಕರಿಸಲಾಗಿದೆ",
    "Trunk classified as healthy": "ಕಾಂಡ ಆರೋಗ್ಯಕರವೆಂದು ವರ್ಗೀಕರಿಸಲಾಗಿದೆ",
    "Palm base classified as healthy": "ಮರದ ಬುಡ ಆರೋಗ್ಯಕರವೆಂದು ವರ್ಗೀಕರಿಸಲಾಗಿದೆ",
    "Continue routine monitoring.": "ನಿಯಮಿತವಾಗಿ ಪರಿಶೀಲನೆ ಮುಂದುವರಿಸಿ.",
    "Repeat the assessment if new symptoms appear.": "ಹೊಸ ಲಕ್ಷಣಗಳು ಕಂಡುಬಂದರೆ ಮರುಪರಿಶೀಲಿಸಿ.",
    "Wet and humid weather indicator: inspect the plantation for rot symptoms and maintain good drainage.": "ತೇವಾಂಶ ಮತ್ತು ಆರ್ದ್ರತೆ ಹೆಚ್ಚಿರುವ ಸೂಚನೆ: ಕೊಳೆತ ಲಕ್ಷಣಗಳನ್ನು ಪರಿಶೀಲಿಸಿ, ನೀರು ಸರಿಯಾಗಿ ಹರಿಯುವಂತೆ ನೋಡಿಕೊಳ್ಳಿ.",
    "Farm condition: poor drainage was selected. Check for standing water and improve drainage where appropriate.": "ತೋಟದ ಸ್ಥಿತಿ: ನೀರು ಸರಿಯಾಗಿ ಹರಿಯದಿರುವ ಆಯ್ಕೆಯಾಗಿದೆ. ನೀರು ನಿಂತಿದೆಯೇ ಪರಿಶೀಲಿಸಿ; ಅಗತ್ಯವಿದ್ದರೆ ನೀರು ಹರಿವನ್ನು ಸುಧಾರಿಸಿ.",
    "Irrigation concern: check whether excess irrigation is causing water stagnation.": "ನೀರಾವರಿ ಗಮನಿಸಿ: ಅತಿಯಾದ ನೀರಾವರಿಯಿಂದ ನೀರು ನಿಲ್ಲುತ್ತಿದೆಯೇ ಪರಿಶೀಲಿಸಿ.",
    "Irrigation concern: inspect soil moisture and adjust irrigation to crop needs and local conditions.": "ನೀರಾವರಿ ಗಮನಿಸಿ: ಮಣ್ಣಿನ ತೇವಾಂಶ ಪರಿಶೀಲಿಸಿ, ಬೆಳೆ ಅಗತ್ಯ ಮತ್ತು ಸ್ಥಳೀಯ ಪರಿಸ್ಥಿತಿಗೆ ಅನುಗುಣವಾಗಿ ನೀರಾವರಿ ಹೊಂದಿಸಿ.",
    "Seasonal context: inspect susceptible plant parts more frequently during prolonged wet weather.": "ಋತು ಸೂಚನೆ: ದೀರ್ಘಕಾಲ ಮಳೆ ಅಥವಾ ತೇವಾಂಶವಿದ್ದಾಗ ಸಸ್ಯದ ಸೂಕ್ಷ್ಮ ಭಾಗಗಳನ್ನು ಹೆಚ್ಚು ಬಾರಿ ಪರಿಶೀಲಿಸಿ.",
    "No selected environmental factor triggered the simple advisory rules. This does not mean disease risk is absent.": "ಆಯ್ಕೆ ಮಾಡಿದ ಪರಿಸರ ಅಂಶಗಳಿಂದ ಸರಳ ಸಲಹೆ ನಿಯಮಗಳು ಸಕ್ರಿಯವಾಗಿಲ್ಲ. ಇದರಿಂದ ರೋಗದ ಅಪಾಯ ಇಲ್ಲವೆಂದು ಅರ್ಥವಲ್ಲ.",
    "Check bunches and nuts for water-soaked lesions, rot, and premature nut fall.": "ಗೊಂಚಲು ಮತ್ತು ಅಡಿಕೆಗಳಲ್ಲಿ ನೀರುತೇವದ ಗಾಯಗಳು, ಕೊಳೆತ ಮತ್ತು ಅಕಾಲಿಕ ಅಡಿಕೆ ಉದುರುವಿಕೆ ಇದೆಯೇ ಪರಿಶೀಲಿಸಿ.",
    "Inspect affected bunches and nearby palms.": "ಬಾಧಿತ ಗೊಂಚಲುಗಳು ಮತ್ತು ಹತ್ತಿರದ ಮರಗಳನ್ನು ಪರಿಶೀಲಿಸಿ.",
    "Remove fallen rotten nuts and maintain garden sanitation.": "ಉದುರಿದ ಕೊಳೆತ ಅಡಿಕೆಗಳನ್ನು ತೆಗೆದು ತೋಟವನ್ನು ಸ್ವಚ್ಛವಾಗಿಡಿ.",
    "Keep drainage channels clear.": "ನೀರು ಹರಿಯುವ ಕಾಲುವೆಗಳನ್ನು ಸ್ವಚ್ಛವಾಗಿಡಿ.",
    "Seek local agricultural advice for disease-specific management.": "ರೋಗ ನಿರ್ವಹಣೆಗೆ ಸ್ಥಳೀಯ ಕೃಷಿ ತಜ್ಞರ ಸಲಹೆ ಪಡೆಯಿರಿ.",
    "Check the trunk for reddish-brown exudation, lesions, or deteriorating tissue.": "ಕಾಂಡದಲ್ಲಿ ಕೆಂಪು-ಕಂದು ದ್ರವ ಸ್ರಾವ, ಗಾಯಗಳು ಅಥವಾ ಅಂಗಾಂಶ ಹಾನಿ ಇದೆಯೇ ಪರಿಶೀಲಿಸಿ.",
    "Inspect the affected trunk without cutting into it.": "ಕಾಂಡವನ್ನು ಕತ್ತರಿಸದೆ ಬಾಧಿತ ಭಾಗವನ್ನು ಪರಿಶೀಲಿಸಿ.",
    "Avoid mechanical injury to the stem.": "ಕಾಂಡಕ್ಕೆ ಯಾಂತ್ರಿಕ ಗಾಯವಾಗದಂತೆ ನೋಡಿಕೊಳ್ಳಿ.",
    "Check drainage around the palm.": "ಮರದ ಸುತ್ತ ನೀರು ಸರಿಯಾಗಿ ಹರಿಯುತ್ತಿದೆಯೇ ಪರಿಶೀಲಿಸಿ.",
    "Arrange an agricultural expert's assessment.": "ಕೃಷಿ ತಜ್ಞರಿಂದ ಪರಿಶೀಲನೆ ಮಾಡಿಸಿ.",
    "Inspect the central shoot for feeding damage, holes, or frass.": "ಮಧ್ಯದ ಚಿಗುರಿನಲ್ಲಿ ತಿನ್ನುವ ಹಾನಿ, ರಂಧ್ರಗಳು ಅಥವಾ ಕೀಟದ ಮಲ ಇದೆಯೇ ಪರಿಶೀಲಿಸಿ.",
    "Inspect the growing point and nearby palms.": "ಬೆಳೆಯುವ ತುದಿ ಮತ್ತು ಹತ್ತಿರದ ಮರಗಳನ್ನು ಪರಿಶೀಲಿಸಿ.",
    "Avoid damaging the central shoot.": "ಮಧ್ಯದ ಚಿಗುರಿಗೆ ಹಾನಿ ಮಾಡಬೇಡಿ.",
    "Ask an expert to confirm the pest.": "ಕೀಟವನ್ನು ಖಚಿತಪಡಿಸಲು ತಜ್ಞರ ಸಲಹೆ ಪಡೆಯಿರಿ.",
    "Follow locally approved integrated pest-management guidance.": "ಸ್ಥಳೀಯವಾಗಿ ಅನುಮೋದಿತ ಸಮಗ್ರ ಕೀಟ ನಿರ್ವಹಣಾ ಮಾರ್ಗದರ್ಶನ ಅನುಸರಿಸಿ.",
    "Check for trunk cracks, splitting, wounds, or discoloration.": "ಕಾಂಡದಲ್ಲಿ ಬಿರುಕು, ಸೀಳು, ಗಾಯ ಅಥವಾ ಬಣ್ಣ ಬದಲಾವಣೆ ಇದೆಯೇ ಪರಿಶೀಲಿಸಿ.",
    "Monitor whether the crack is expanding.": "ಬಿರುಕು ಹೆಚ್ಚಾಗುತ್ತಿದೆಯೇ ಗಮನಿಸಿ.",
    "Avoid further injury to the trunk.": "ಕಾಂಡಕ್ಕೆ ಮತ್ತಷ್ಟು ಗಾಯವಾಗದಂತೆ ನೋಡಿಕೊಳ್ಳಿ.",
    "Check for waterlogging and other stress factors.": "ನೀರು ನಿಲ್ಲುವಿಕೆ ಮತ್ತು ಇತರ ಒತ್ತಡದ ಕಾರಣಗಳನ್ನು ಪರಿಶೀಲಿಸಿ.",
    "Seek expert assessment for deep or worsening cracks.": "ಆಳವಾದ ಅಥವಾ ಹೆಚ್ಚಾಗುತ್ತಿರುವ ಬಿರುಕುಗಳಿಗೆ ತಜ್ಞರ ಪರಿಶೀಲನೆ ಪಡೆಯಿರಿ.",
    "Check for progressive yellowing, declining growth, and reduced palm vigour.": "ಹಳದಿ ಬಣ್ಣ ಹೆಚ್ಚಾಗುವುದು, ಬೆಳವಣಿಗೆ ಕುಂಠಿತವಾಗುವುದು ಮತ್ತು ಮರದ ಚೈತನ್ಯ ಕಡಿಮೆಯಾಗುವುದನ್ನು ಪರಿಶೀಲಿಸಿ.",
    "Inspect whether multiple leaves or palms are affected.": "ಹಲವು ಎಲೆಗಳು ಅಥವಾ ಮರಗಳು ಬಾಧಿತವಾಗಿವೆಯೇ ಪರಿಶೀಲಿಸಿ.",
    "Check drainage and soil nutrient status.": "ನೀರು ಹರಿವು ಮತ್ತು ಮಣ್ಣಿನ ಪೋಷಕಾಂಶ ಸ್ಥಿತಿಯನ್ನು ಪರಿಶೀಲಿಸಿ.",
    "Avoid assuming all yellowing is caused by this disease.": "ಎಲ್ಲಾ ಹಳದಿ ಬಣ್ಣಕ್ಕೂ ಇದೇ ರೋಗ ಕಾರಣವೆಂದು ಊಹಿಸಬೇಡಿ.",
    "Consult an agricultural expert for confirmation and management.": "ರೋಗ ಖಚಿತಪಡಿಸಲು ಮತ್ತು ನಿರ್ವಹಣೆಗೆ ಕೃಷಿ ತಜ್ಞರನ್ನು ಸಂಪರ್ಕಿಸಿ.",
    "The model classified the uploaded plant part as healthy.": "ಮಾದರಿಯು ಅಪ್‌ಲೋಡ್ ಮಾಡಿದ ಸಸ್ಯದ ಭಾಗವನ್ನು ಆರೋಗ್ಯಕರವೆಂದು ವರ್ಗೀಕರಿಸಿದೆ.",
    "The model predicted a class that requires further assessment.": "ಮಾದರಿಯು ಹೆಚ್ಚಿನ ಪರಿಶೀಲನೆ ಅಗತ್ಯವಿರುವ ವರ್ಗವನ್ನು ಸೂಚಿಸಿದೆ.",
    "Consult an agricultural expert for confirmation.": "ಖಚಿತಪಡಿಸಲು ಕೃಷಿ ತಜ್ಞರನ್ನು ಸಂಪರ್ಕಿಸಿ.",
}

CLASS_TRANSLATIONS = {
    "Healthy_Leaf": "ಆರೋಗ್ಯಕರ ಎಲೆ", "Healthy_Nut": "ಆರೋಗ್ಯಕರ ಅಡಿಕೆ",
    "Healthy_Trunk": "ಆರೋಗ್ಯಕರ ಕಾಂಡ", "Mahali_Koleroga": "ಮಹಾಳಿ / ಕೊಳೆರೋಗ",
    "Stem_bleeding": "ಕಾಂಡದಿಂದ ರಸಸ್ರಾವ", "bud borer": "ಮೊಗ್ಗು ಕೊರೆಯುವ ಕೀಟ",
    "healthy_foot": "ಆರೋಗ್ಯಕರ ಮರದ ಬುಡ", "stem cracking": "ಕಾಂಡ ಬಿರುಕು",
    "yellow leaf disease": "ಹಳದಿ ಎಲೆ ರೋಗ",
}

def translate_class(class_name):
    if st.session_state.get("language", "English") == "Kannada":
        return CLASS_TRANSLATIONS.get(class_name, class_name)
    return class_name

def tr(text):
    """Translate known interface/advisory strings into Kannada; default to English."""
    return TRANSLATIONS.get(text, text) if st.session_state.get("language", "English") == "Kannada" else text


st.set_page_config(
    page_title="Arecanut Environment Advisor",
    page_icon="🌿",
    layout="wide",
)

HEALTHY_CLASSES = {
    "Healthy_Leaf",
    "Healthy_Nut",
    "Healthy_Trunk",
    "healthy_foot",
}

DISEASE_GUIDANCE = {
    "Mahali_Koleroga": {
        "name": "Possible Mahali / Koleroga",
        "symptoms": "Check bunches and nuts for water-soaked lesions, rot, and premature nut fall.",
        "actions": [
            "Inspect affected bunches and nearby palms.",
            "Remove fallen rotten nuts and maintain garden sanitation.",
            "Keep drainage channels clear.",
            "Seek local agricultural advice for disease-specific management.",
        ],
    },
    "Stem_bleeding": {
        "name": "Possible Stem Bleeding",
        "symptoms": "Check the trunk for reddish-brown exudation, lesions, or deteriorating tissue.",
        "actions": [
            "Inspect the affected trunk without cutting into it.",
            "Avoid mechanical injury to the stem.",
            "Check drainage around the palm.",
            "Arrange an agricultural expert's assessment.",
        ],
    },
    "bud borer": {
        "name": "Possible Bud Borer",
        "symptoms": "Inspect the central shoot for feeding damage, holes, or frass.",
        "actions": [
            "Inspect the growing point and nearby palms.",
            "Avoid damaging the central shoot.",
            "Ask an expert to confirm the pest.",
            "Follow locally approved integrated pest-management guidance.",
        ],
    },
    "stem cracking": {
        "name": "Possible Stem Cracking",
        "symptoms": "Check for trunk cracks, splitting, wounds, or discoloration.",
        "actions": [
            "Monitor whether the crack is expanding.",
            "Avoid further injury to the trunk.",
            "Check for waterlogging and other stress factors.",
            "Seek expert assessment for deep or worsening cracks.",
        ],
    },
    "yellow leaf disease": {
        "name": "Possible Yellow Leaf Disease",
        "symptoms": "Check for progressive yellowing, declining growth, and reduced palm vigour.",
        "actions": [
            "Inspect whether multiple leaves or palms are affected.",
            "Check drainage and soil nutrient status.",
            "Avoid assuming all yellowing is caused by this disease.",
            "Consult an agricultural expert for confirmation and management.",
        ],
    },
}

HEALTHY_GUIDANCE = {
    "Healthy_Leaf": "Leaf classified as healthy",
    "Healthy_Nut": "Nut classified as healthy",
    "Healthy_Trunk": "Trunk classified as healthy",
    "healthy_foot": "Palm base classified as healthy",
}


def get_weather(city):
    geo_response = requests.get(
        "https://geocoding-api.open-meteo.com/v1/search",
        params={
            "name": city,
            "count": 5,
            "language": "en",
            "countryCode": "IN",
        },
        timeout=15,
    )
    geo_response.raise_for_status()
    places = geo_response.json().get("results", [])

    if not places:
        raise ValueError("Location not found. Try a nearby town or city.")

    # Select the first matching Indian location.
    place = places[0]

    response = requests.get(
        "https://api.open-meteo.com/v1/forecast",
        params={
            "latitude": place["latitude"],
            "longitude": place["longitude"],
            "current": (
                "temperature_2m,relative_humidity_2m,"
                "precipitation,rain"
            ),
            "daily": "precipitation_sum",
            "forecast_days": 3,
            "timezone": "auto",
        },
        timeout=15,
    )
    response.raise_for_status()
    return place, response.json()


def create_advisory(
    predicted_class,
    humidity,
    rain,
    recent_rain,
    drainage,
    irrigation,
    season,
):
    is_healthy = predicted_class in HEALTHY_CLASSES
    disease = DISEASE_GUIDANCE.get(predicted_class)

    report = []

    # Environmental observations are indicators, not a diagnosis.
    wet_weather = (
        humidity is not None
        and humidity >= 85
        and (rain > 0 or recent_rain)
    )

    if wet_weather:
        report.append(
            "Wet and humid weather indicator: inspect the plantation "
            "for rot symptoms and maintain good drainage."
        )

    if drainage == "Poor drainage / waterlogging":
        report.append(
            "Farm condition: poor drainage was selected. Check for "
            "standing water and improve drainage where appropriate."
        )

    if irrigation == "Excess water / waterlogging":
        report.append(
            "Irrigation concern: check whether excess irrigation is "
            "causing water stagnation."
        )

    if irrigation == "Low water availability":
        report.append(
            "Irrigation concern: inspect soil moisture and adjust "
            "irrigation to crop needs and local conditions."
        )

    if season == "Monsoon / rainy season":
        report.append(
            "Seasonal context: inspect susceptible plant parts more "
            "frequently during prolonged wet weather."
        )

    if is_healthy:
        status = "Classified as healthy"
        actions = [
            "Continue routine monitoring.",
            "Repeat the assessment if new symptoms appear.",
        ]
        if disease is None:
            description = HEALTHY_GUIDANCE.get(
                predicted_class,
                "The model classified the uploaded plant part as healthy.",
            )
        else:
            description = disease["symptoms"]
    else:
        status = "Possible disease or pest condition"
        description = disease["symptoms"] if disease else (
            "The model predicted a class that requires further assessment."
        )
        actions = disease["actions"] if disease else [
            "Consult an agricultural expert for confirmation."
        ]

    # Combine image-based guidance with relevant environmental context.
    actions.extend(report)

    if not report:
        report.append(
            "No selected environmental factor triggered the simple "
            "advisory rules. This does not mean disease risk is absent."
        )

    return status, description, actions, report


st.session_state.setdefault("language", "English")
selected_language = st.selectbox(
    "Language / ಭಾಷೆ",
    options=["English", "Kannada"],
    format_func=lambda value: "English" if value == "English" else "ಕನ್ನಡ (Kannada)",
    key="language",
)

st.title(tr("🌿 Arecanut Disease & Environment Advisor"))
st.write(tr(
    "Combine an AI image prediction with local weather and plantation "
    "conditions to receive a contextual advisory."
))

st.warning(tr(
    "This is a screening tool, not a confirmed diagnosis. "
    "Environmental rules are advisory and have not been trained "
    "as a separate disease-risk model."
))

st.header(tr("1. Upload the plant image"))

uploaded_file = st.file_uploader(
    tr("Choose an arecanut image"),
    type=["jpg", "jpeg", "png", "webp"],
)

if uploaded_file:
    st.image(
        Image.open(BytesIO(uploaded_file.getvalue())).convert("RGB"),
        caption=tr("Uploaded plant image"),
        width=350,
    )

st.header(tr("2. Select the plantation environment"))

city_options = [location for location in LOCATIONS if location != "Other / ಬೇರೆ ಸ್ಥಳ"]
city = st.selectbox(
    tr("Nearest town or city in India"),
    options=city_options,
    index=0,
    help=("Choose the closest listed town to avoid spelling errors."
          if selected_language == "English" else "ಕಾಗುಣಿತದ ತಪ್ಪು ತಪ್ಪಿಸಲು ಹತ್ತಿರದ ಪಟ್ಟಣವನ್ನು ಆಯ್ಕೆಮಾಡಿ."),
)

col1, col2 = st.columns(2)

with col1:
    drainage = st.selectbox(
        tr("Soil drainage"),
        [
            "Well-drained",
            "Moderate drainage",
            "Poor drainage / waterlogging",
            "Not sure",
        ],
        format_func=tr,
    )

    irrigation = st.selectbox(
        tr("Irrigation condition"),
        [
            "Normal irrigation",
            "Excess water / waterlogging",
            "Low water availability",
            "Not sure",
        ],
        format_func=tr,
    )

with col2:
    season = st.selectbox(
        tr("Current season"),
        [
            "Monsoon / rainy season",
            "Post-monsoon",
            "Summer / dry season",
            "Other / unsure",
        ],
        format_func=tr,
    )

st.caption(tr(
    "Weather comes from the selected town. If your plantation is far "
    "from that town, conditions may differ."
))

st.header(tr("3. Analyze image and environment"))

if st.button(tr("Analyze Plant & Environment"), type="primary"):
    if not uploaded_file:
        st.error(tr("Please upload a plant image first."))
    elif not city:
        st.error(tr("Please select a location."))
    else:
        try:
            with st.spinner(
                tr("Getting model prediction and environmental data...")
            ):
                # Existing trained image model
                prediction_response = requests.post(
                    API_URL,
                    files={
                        "file": (
                            uploaded_file.name,
                            uploaded_file.getvalue(),
                            uploaded_file.type or "image/jpeg",
                        )
                    },
                    timeout=180,
                )
                prediction_response.raise_for_status()
                prediction = prediction_response.json()

                # Current weather and short rainfall forecast
                place, weather_data = get_weather(city.split(",")[0].strip())
                current = weather_data["current"]

                humidity = current.get("relative_humidity_2m")
                rain = current.get("rain") or 0
                precipitation = current.get("precipitation") or 0

                daily = weather_data.get("daily", {})
                rain_totals = daily.get("precipitation_sum", [])
                forecast_rain = any(
                    value is not None and value >= 10
                    for value in rain_totals
                )

                # Combined advisory
                status, description, actions, environment_notes = (
                    create_advisory(
                        predicted_class=prediction["predicted_class"],
                        humidity=humidity,
                        rain=rain,
                        recent_rain=(precipitation > 0 or forecast_rain),
                        drainage=drainage,
                        irrigation=irrigation,
                        season=season,
                    )
                )

                st.session_state["combined_report"] = {
                    "prediction": prediction,
                    "status": status,
                    "description": description,
                    "actions": actions,
                    "environment_notes": environment_notes,
                    "place": place,
                    "weather": current,
                    "rain_totals": rain_totals,
                    "drainage": drainage,
                    "irrigation": irrigation,
                    "season": season,
                }

        except requests.exceptions.ConnectionError:
            st.error(tr(
                "Cannot connect to FastAPI. Make sure the backend "
                "is running at http://127.0.0.1:8000."
            ))
        except requests.exceptions.RequestException as exc:
            st.error(f"Prediction or weather request failed: {exc}")
        except Exception as exc:
            st.error(f"Could not generate the report: {exc}")


# Display the combined report
report = st.session_state.get("combined_report")

if report:
    prediction = report["prediction"]
    weather = report["weather"]
    place = report["place"]

    st.divider()
    st.header(tr("4. Combined analysis report"))

    st.subheader(tr("Image-based result"))
    st.metric(tr("Predicted class"), translate_class(prediction["predicted_class"]))
    st.metric(
        tr("Model confidence"),
        f"{float(prediction['confidence']):.2f}%",
    )

    if report["status"] == "Classified as healthy":
        st.success(tr(report["status"]))
    else:
        st.warning(tr(report["status"]))

    st.write(tr(report["description"]))

    st.subheader(tr("Environmental conditions"))

    a, b, c = st.columns(3)

    with a:
        value = weather.get("temperature_2m")
        st.metric(tr("Temperature"), f"{value} °C" if value is not None else "N/A")

    with b:
        value = weather.get("relative_humidity_2m")
        st.metric(tr("Humidity"), f"{value}%" if value is not None else "N/A")

    with c:
        value = weather.get("precipitation")
        st.metric(tr("Current precipitation"), f"{value} mm" if value is not None else "N/A")

    st.write(f"**{tr('Weather location')}:** {place['name']}, {place.get('country', 'India')}")
    st.write(f"**{tr('Soil drainage')}:** {tr(report['drainage'])}")
    st.write(f"**{tr('Irrigation condition')}:** {tr(report['irrigation'])}")
    st.write(f"**{tr('Current season')}:** {tr(report['season'])}")

    st.subheader(tr("Environmental observations"))
    for note in report["environment_notes"]:
        st.markdown(f"- {tr(note)}")

    st.subheader(tr("Recommended next steps"))
    for action in report["actions"]:
        st.markdown(f"- {tr(action)}")

    st.info(tr(
        "The image prediction and environmental observations are "
        "combined using transparent rules. These rules do not establish "
        "causation or provide a validated numerical disease-risk score."
    ))

    st.caption(tr(
        "For disease-specific management, consult ICAR-CPCRI or your "
        "local agricultural extension officer. Do not choose pesticides "
        "solely from this automated report."
    ))


# ---------------------------------------------------------------------------
# Basic local rule-based voice assistant (no paid API required)
# Typed chat is handled by Python; speech playback uses the browser's built-in
# SpeechSynthesis API. This first version does not listen to microphone input.
# ---------------------------------------------------------------------------
st.divider()
st.header("🎙️ Arecanut Voice Assistant / ಅಡಿಕೆ ಧ್ವನಿ ಸಹಾಯಕ")
st.caption(
    "Ask a question about the detected arecanut condition. This basic assistant "
    "uses prepared guidance, not a generative AI model. Use the speaker button "
    "under an answer to hear it aloud."
    if st.session_state.get("language", "English") == "English"
    else "ಅಡಿಕೆ ಸ್ಥಿತಿಯ ಬಗ್ಗೆ ಪ್ರಶ್ನೆ ಕೇಳಿ. ಈ ಮೂಲ ಸಹಾಯಕ ಪೂರ್ವಸಿದ್ಧ ಸಲಹೆಗಳನ್ನು ಬಳಸುತ್ತದೆ. ಉತ್ತರದ ಕೆಳಗಿನ ಧ್ವನಿ ಬಟನ್ ಒತ್ತಿ ಕೇಳಿ."
)


def local_arecanut_answer(question: str) -> str:
    """Small offline FAQ using current report context where available."""
    q = question.lower().strip()
    report_now = st.session_state.get("combined_report", {})
    pred_now = report_now.get("prediction", {})
    predicted = pred_now.get("predicted_class", "")
    confidence = pred_now.get("confidence")
    lang = st.session_state.get("language", "English")
    kannada = lang == "Kannada"

    if any(word in q for word in ["current result", "prediction", "detected", "what disease", "ನನ್ನ ಫಲಿತಾಂಶ", "ಯಾವ ರೋಗ"]):
        if not predicted:
            return ("Please analyze a plant image first. Then ask me about the latest prediction."
                    if not kannada else "ಮೊದಲು ಸಸ್ಯದ ಚಿತ್ರವನ್ನು ವಿಶ್ಲೇಷಿಸಿ. ನಂತರ ಫಲಿತಾಂಶದ ಬಗ್ಗೆ ಕೇಳಿ.")
        conf_text = f" Model confidence: {confidence}%." if confidence is not None else ""
        return ((f"The latest image prediction is {predicted}.{conf_text} This is a screening result, not a confirmed diagnosis. Please check the plant symptoms and consult an agricultural expert if needed.")
                if not kannada else f"ಇತ್ತೀಚಿನ ಚಿತ್ರ ಫಲಿತಾಂಶ: {translate_class(predicted)}.{(' ಮಾದರಿಯ ವಿಶ್ವಾಸಮಟ್ಟ: ' + str(confidence) + '%') if confidence is not None else ''} ಇದು ಪ್ರಾಥಮಿಕ ಫಲಿತಾಂಶ ಮಾತ್ರ; ಖಚಿತ ರೋಗನಿರ್ಣಯವಲ್ಲ. ಲಕ್ಷಣಗಳನ್ನು ಪರಿಶೀಲಿಸಿ ಅಗತ್ಯವಿದ್ದರೆ ಕೃಷಿ ತಜ್ಞರನ್ನು ಸಂಪರ್ಕಿಸಿ.")
    if any(word in q for word in ["mahali", "koleroga", "ಕೊಳೆರೋಗ", "ಮಹಾಳಿ"]):
        return ("For possible Mahali or Koleroga, inspect bunches and nuts for water-soaked lesions, rot, and premature nut fall. Remove fallen rotten nuts, keep drainage channels clear, and ask a local agricultural expert about suitable management. Do not choose pesticides from this chat alone."
                if not kannada else "ಮಹಾಳಿ ಅಥವಾ ಕೊಳೆರೋಗದ ಶಂಕೆಯಿದ್ದರೆ ಗೊಂಚಲು ಮತ್ತು ಅಡಿಕೆಗಳಲ್ಲಿ ತೇವದ ಗಾಯಗಳು, ಕೊಳೆತ ಮತ್ತು ಅಕಾಲಿಕ ಉದುರುವಿಕೆ ಪರಿಶೀಲಿಸಿ. ಕೊಳೆತ ಅಡಿಕೆಗಳನ್ನು ತೆಗೆದು ನೀರು ಹರಿಯುವ ಕಾಲುವೆಗಳನ್ನು ಸ್ವಚ್ಛವಾಗಿಡಿ. ಸೂಕ್ತ ನಿರ್ವಹಣೆಗೆ ಸ್ಥಳೀಯ ಕೃಷಿ ತಜ್ಞರನ್ನು ಸಂಪರ್ಕಿಸಿ.")
    if any(word in q for word in ["stem bleeding", "bleeding", "ರಸಸ್ರಾವ"]):
        return ("For possible stem bleeding, look for reddish-brown fluid, lesions, or damaged tissue on the trunk. Avoid injuring the stem, check drainage around the palm, and arrange an agricultural expert's assessment."
                if not kannada else "ಕಾಂಡದಿಂದ ರಸಸ್ರಾವದ ಶಂಕೆಯಿದ್ದರೆ ಕೆಂಪು-ಕಂದು ದ್ರವ, ಗಾಯಗಳು ಅಥವಾ ಅಂಗಾಂಶ ಹಾನಿ ಪರಿಶೀಲಿಸಿ. ಕಾಂಡಕ್ಕೆ ಗಾಯ ಮಾಡಬೇಡಿ, ನೀರು ಸರಿಯಾಗಿ ಹರಿಯುತ್ತಿದೆಯೇ ನೋಡಿ ಮತ್ತು ಕೃಷಿ ತಜ್ಞರಿಂದ ಪರಿಶೀಲನೆ ಮಾಡಿಸಿ.")
    if any(word in q for word in ["bud borer", "borer", "ಮೊಗ್ಗು"]):
        return ("For possible bud borer, inspect the central shoot for feeding damage, holes, or frass. Avoid damaging the growing point and ask an expert to confirm the pest before choosing any control method."
                if not kannada else "ಮೊಗ್ಗು ಕೊರೆಯುವ ಕೀಟದ ಶಂಕೆಯಿದ್ದರೆ ಮಧ್ಯದ ಚಿಗುರಿನಲ್ಲಿ ತಿನ್ನುವ ಹಾನಿ, ರಂಧ್ರಗಳು ಅಥವಾ ಕೀಟದ ಮಲ ಇದೆಯೇ ನೋಡಿ. ಬೆಳೆಯುವ ತುದಿಗೆ ಹಾನಿ ಮಾಡಬೇಡಿ; ನಿಯಂತ್ರಣ ಕ್ರಮಕ್ಕೂ ಮೊದಲು ತಜ್ಞರಿಂದ ಕೀಟವನ್ನು ಖಚಿತಪಡಿಸಿ.")
    if any(word in q for word in ["yellow leaf", "yellowing", "ಹಳದಿ ಎಲೆ"]):
        return ("Yellowing can have several causes. Check whether multiple leaves or palms are affected, review drainage and soil nutrient status, and consult an agricultural expert rather than assuming one disease is responsible."
                if not kannada else "ಎಲೆ ಹಳದಿಯಾಗಲು ಹಲವು ಕಾರಣಗಳಿರಬಹುದು. ಹಲವು ಎಲೆಗಳು ಅಥವಾ ಮರಗಳು ಬಾಧಿತವಾಗಿವೆಯೇ ನೋಡಿ, ನೀರು ಹರಿವು ಮತ್ತು ಮಣ್ಣಿನ ಪೋಷಕಾಂಶ ಪರಿಶೀಲಿಸಿ. ಒಂದೇ ರೋಗವೆಂದು ಊಹಿಸದೆ ಕೃಷಿ ತಜ್ಞರನ್ನು ಸಂಪರ್ಕಿಸಿ.")
    if any(word in q for word in ["water", "rain", "humidity", "weather", "ಮಳೆ", "ಹವಾಮಾನ", "ನೀರು"]):
        if report_now.get("weather"):
            w = report_now["weather"]
            temp = w.get("temperature_2m", "N/A")
            humidity = w.get("relative_humidity_2m", "N/A")
            rain = w.get("precipitation", "N/A")
            return (f"The latest selected-town weather in your report is {temp} °C, humidity {humidity}%, and precipitation {rain} mm. Local plantation conditions may differ. Ensure drainage is clear and avoid overwatering."
                    if not kannada else f"ವರದಿಯಲ್ಲಿರುವ ಆಯ್ದ ಪಟ್ಟಣದ ಹವಾಮಾನ: ತಾಪಮಾನ {temp} °C, ಆರ್ದ್ರತೆ {humidity}%, ಮಳೆ {rain} mm. ನಿಮ್ಮ ತೋಟದ ಪರಿಸ್ಥಿತಿ ಭಿನ್ನವಾಗಿರಬಹುದು. ನೀರು ಹರಿವು ಸರಿಯಾಗಿರಲಿ ಮತ್ತು ಅತಿಯಾದ ನೀರಾವರಿ ತಪ್ಪಿಸಿ.")
        return ("Analyze an image and select a town first so I can refer to the latest weather shown in your report."
                if not kannada else "ವರದಿಯ ಹವಾಮಾನವನ್ನು ವಿವರಿಸಲು ಮೊದಲು ಚಿತ್ರವನ್ನು ವಿಶ್ಲೇಷಿಸಿ ಮತ್ತು ಪಟ್ಟಣವನ್ನು ಆಯ್ಕೆಮಾಡಿ.")
    if any(word in q for word in ["healthy", "healthy?", "ಆರೋಗ್ಯ", "ಚಿಕಿತ್ಸೆ", "treatment", "what should i do", "ಸಲಹೆ"]):
        if report_now.get("actions"):
            actions = report_now["actions"][:4]
            return (("Based on the latest report, suggested next steps are: " + " ".join(actions) + " This is general guidance; seek expert confirmation for disease-specific treatment.")
                    if not kannada else "ಇತ್ತೀಚಿನ ವರದಿಯ ಆಧಾರದ ಮುಂದಿನ ಕ್ರಮಗಳು: " + " ".join(actions) + " ಇವು ಸಾಮಾನ್ಯ ಸಲಹೆಗಳು; ರೋಗ ನಿರ್ವಹಣೆಗೆ ತಜ್ಞರ ದೃಢೀಕರಣ ಪಡೆಯಿರಿ.")
        return ("Upload a plant image and run the analysis first. I can then explain the result and general next steps."
                if not kannada else "ಮೊದಲು ಸಸ್ಯದ ಚಿತ್ರವನ್ನು ಅಪ್‌ಲೋಡ್ ಮಾಡಿ ವಿಶ್ಲೇಷಿಸಿ. ನಂತರ ಫಲಿತಾಂಶ ಮತ್ತು ಸಾಮಾನ್ಯ ಮುಂದಿನ ಕ್ರಮಗಳನ್ನು ವಿವರಿಸುತ್ತೇನೆ.")
    return ("I can help with the latest prediction, Mahali/Koleroga, stem bleeding, bud borer, yellow leaf symptoms, weather, and general next steps. Try asking one of those questions."
            if not kannada else "ಇತ್ತೀಚಿನ ಫಲಿತಾಂಶ, ಮಹಾಳಿ/ಕೊಳೆರೋಗ, ಕಾಂಡದ ರಸಸ್ರಾವ, ಮೊಗ್ಗು ಕೊರೆಯುವ ಕೀಟ, ಹಳದಿ ಎಲೆ ಲಕ್ಷಣಗಳು, ಹವಾಮಾನ ಮತ್ತು ಸಾಮಾನ್ಯ ಸಲಹೆಗಳ ಬಗ್ಗೆ ಕೇಳಬಹುದು.")

if "voice_chat_history" not in st.session_state:
    st.session_state.voice_chat_history = []

for chat_index, chat_item in enumerate(st.session_state.voice_chat_history):
    with st.chat_message(chat_item["role"]):
        st.write(chat_item["content"])
        if chat_item["role"] == "assistant":
            speech_text = json.dumps(chat_item["content"], ensure_ascii=False)
            speech_lang = "kn-IN" if st.session_state.get("language") == "Kannada" else "en-IN"
            # Keep the speech button and its click handler inside one component.
            # Show useful status when browser speech is unavailable or fails.
            components.html(
                f"""<!doctype html>
<html><head><meta charset="utf-8"></head>
<body style="font-family: sans-serif; margin: 0;">
  <button id="speak-btn" style="padding:8px 12px; cursor:pointer;">
    🔊 Speak answer / ಉತ್ತರ ಕೇಳಿ
  </button>
  <span id="speech-status" role="status" style="margin-left:8px;font-size:13px;"></span>
  <script>
    const button = document.getElementById('speak-btn');
    const status = document.getElementById('speech-status');
    const textToSpeak = {speech_text};
    const language = {json.dumps(speech_lang)};

    button.addEventListener('click', () => {{
      if (!('speechSynthesis' in window) || !( 'SpeechSynthesisUtterance' in window)) {{
        status.textContent = 'Speech is not supported by this browser.';
        return;
      }}
      try {{
        window.speechSynthesis.cancel();
        const utterance = new SpeechSynthesisUtterance(textToSpeak);
        utterance.lang = language;
        utterance.rate = 0.9;
        utterance.pitch = 1;
        utterance.volume = 1;
        utterance.onstart = () => {{ status.textContent = 'Speaking…'; }};
        utterance.onend = () => {{ status.textContent = 'Finished'; }};
        utterance.onerror = (event) => {{ status.textContent = 'Speech error: ' + event.error; }};
        const voices = window.speechSynthesis.getVoices();
        const languagePrefix = language.split('-')[0].toLowerCase();
        const matchingVoice = voices.find(v => v.lang.toLowerCase() === language.toLowerCase())
          || voices.find(v => v.lang.toLowerCase().startsWith(languagePrefix));
        if (matchingVoice) utterance.voice = matchingVoice;
        window.speechSynthesis.speak(utterance);
        status.textContent = voices.length ? 'Starting speech…' : 'Starting speech (browser voice)…';
      }} catch (error) {{
        status.textContent = 'Could not start speech: ' + error.message;
      }}
    }});
  </script>
</body></html>""",
                height=65,
                scrolling=False,
            )

user_question = st.chat_input(
    "Ask about disease, weather, or treatment…" if st.session_state.get("language") == "English"
    else "ರೋಗ, ಹವಾಮಾನ ಅಥವಾ ಸಲಹೆಯ ಬಗ್ಗೆ ಕೇಳಿ…"
)
if user_question:
    st.session_state.voice_chat_history.append({"role": "user", "content": user_question})
    answer = local_arecanut_answer(user_question)
    st.session_state.voice_chat_history.append({"role": "assistant", "content": answer})
    st.rerun()

if st.button("Clear voice assistant chat / ಸಂಭಾಷಣೆ ತೆರವುಗೊಳಿಸಿ", key="clear_voice_chat"):
    st.session_state.voice_chat_history = []
    st.rerun()
