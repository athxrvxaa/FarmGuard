import '../models/prediction_result.dart';

class DiseaseDatabase {
  /// 38 PlantVillage classes (MobileNetV3 output order)
  static const List<String> classes = [
    'Apple___Apple_scab',
    'Apple___Black_rot',
    'Apple___Cedar_apple_rust',
    'Apple___healthy',
    'Blueberry___healthy',
    'Cherry_(including_sour)___Powdery_mildew',
    'Cherry_(including_sour)___healthy',
    'Corn_(maize)___Cercospora_leaf_spot Gray_leaf_spot',
    'Corn_(maize)___Common_rust_',
    'Corn_(maize)___Northern_Leaf_Blight',
    'Corn_(maize)___healthy',
    'Grape___Black_rot',
    'Grape___Esca_(Black_Measles)',
    'Grape___Leaf_blight_(Isariopsis_Leaf_Spot)',
    'Grape___healthy',
    'Orange___Haunglongbing_(Citrus_greening)',
    'Peach___Bacterial_spot',
    'Peach___healthy',
    'Pepper,_bell___Bacterial_spot',
    'Pepper,_bell___healthy',
    'Potato___Early_blight',
    'Potato___Late_blight',
    'Potato___healthy',
    'Raspberry___healthy',
    'Soybean___healthy',
    'Squash___Powdery_mildew',
    'Strawberry___Leaf_scorch',
    'Strawberry___healthy',
    'Tomato___Bacterial_spot',
    'Tomato___Early_blight',
    'Tomato___Late_blight',
    'Tomato___Leaf_Mold',
    'Tomato___Septoria_leaf_spot',
    'Tomato___Spider_mites Two-spotted_spider_mite',
    'Tomato___Target_Spot',
    'Tomato___Tomato_Yellow_Leaf_Curl_Virus',
    'Tomato___Tomato_mosaic_virus',
    'Tomato___healthy',
  ];

  static final Map<String, Map<String, dynamic>> _diseaseInfo = {
    'Apple___Apple_scab': {
      'name': 'Apple Scab',
      'crop': 'Apple',
      'severity': 'Moderate',
      'description':
          'Apple scab is caused by the fungus Venturia inaequalis. It appears as olive-green to brown scab-like lesions on leaves and fruit.',
      'treatments': [
        'Apply fungicide (myclobutanil or captan) preventively',
        'Remove and destroy fallen infected leaves in autumn',
        'Prune trees for better air circulation',
        'Plant resistant apple varieties when replacing trees',
      ],
      'prevention': [
        'Apply protective fungicide sprays starting at bud break',
        'Rake and remove fallen leaves to reduce fungal spores',
        'Ensure adequate spacing between trees',
        'Avoid overhead irrigation; use drip watering',
      ],
    },
    'Apple___Black_rot': {
      'name': 'Black Rot',
      'crop': 'Apple',
      'severity': 'Severe',
      'description':
          'Black rot is caused by the fungus Botryosphaeria obtusa, causing fruit rot, leaf spots, and branch cankers.',
      'treatments': [
        'Prune and destroy infected wood 15 cm below visible infection',
        'Apply fungicide during the growing season',
        'Remove mummified fruits from trees',
        'Avoid wounding trees during pruning',
      ],
      'prevention': [
        'Maintain tree vigor with proper fertilization',
        'Remove dead wood and cankers promptly',
        'Apply copper-based dormant sprays',
        'Keep orchard floor clean of debris',
      ],
    },
    'Potato___Early_blight': {
      'name': 'Early Blight',
      'crop': 'Potato',
      'severity': 'Moderate',
      'description':
          'Caused by Alternaria solani, early blight appears as dark brown circular spots with concentric rings on lower leaves.',
      'treatments': [
        'Apply fungicide containing chlorothalonil or mancozeb',
        'Remove and destroy heavily infected leaves',
        'Improve plant nutrition especially potassium',
        'Avoid overhead irrigation',
      ],
      'prevention': [
        'Use certified disease-free seed potatoes',
        'Rotate crops — avoid planting potatoes in same field for 3 years',
        'Maintain good plant spacing for air circulation',
        'Apply mulch to reduce soil splash',
      ],
    },
    'Potato___Late_blight': {
      'name': 'Late Blight',
      'crop': 'Potato',
      'severity': 'Severe',
      'description':
          'Caused by Phytophthora infestans, late blight creates water-soaked lesions that rapidly turn brown. Highly contagious.',
      'treatments': [
        'Apply systemic fungicide (metalaxyl or cymoxanil) immediately',
        'Remove and destroy infected plants and tubers',
        'Do not compost infected material',
        'Harvest tubers promptly to limit spread',
      ],
      'prevention': [
        'Plant resistant varieties',
        'Ensure good drainage in the field',
        'Apply preventive copper-based fungicides',
        'Monitor weather — disease spreads in cool, wet conditions',
      ],
    },
    'Tomato___Early_blight': {
      'name': 'Early Blight',
      'crop': 'Tomato',
      'severity': 'Moderate',
      'description':
          'Caused by Alternaria solani, appears as dark brown spots with concentric rings forming a target pattern on older leaves.',
      'treatments': [
        'Apply fungicide (chlorothalonil or copper-based)',
        'Remove infected lower leaves immediately',
        'Stake plants to improve air circulation',
        'Avoid wetting foliage when watering',
      ],
      'prevention': [
        'Rotate tomatoes with non-solanaceous crops',
        'Water plants at the base in the morning',
        'Mulch around plants to prevent soil splash',
        'Choose resistant tomato varieties',
      ],
    },
    'Tomato___Late_blight': {
      'name': 'Late Blight',
      'crop': 'Tomato',
      'severity': 'Severe',
      'description':
          'Caused by Phytophthora infestans, late blight creates greasy, dark lesions that quickly spread in cool and wet weather.',
      'treatments': [
        'Apply copper-based or systemic fungicide immediately',
        'Remove and bag all infected plant material',
        'Do not work in field when plants are wet',
        'Destroy entire plants if infection is widespread',
      ],
      'prevention': [
        'Plant certified blight-resistant varieties',
        'Avoid overhead watering',
        'Space plants well for good air flow',
        'Monitor plants daily during cool, wet weather',
      ],
    },
    'Tomato___healthy': {
      'name': 'Healthy',
      'crop': 'Tomato',
      'severity': 'Healthy',
      'description': 'No disease detected. Your tomato plant appears healthy!',
      'treatments': ['No treatment needed'],
      'prevention': [
        'Continue regular watering and fertilization',
        'Monitor weekly for early signs of disease',
        'Maintain good air circulation',
        'Practice crop rotation each season',
      ],
    },
    'Pepper,_bell___healthy': {
      'name': 'Healthy',
      'crop': 'Bell Pepper',
      'severity': 'Healthy',
      'description': 'No disease detected. Your bell pepper plant is healthy!',
      'treatments': ['No treatment needed'],
      'prevention': [
        'Water consistently to avoid blossom drop',
        'Apply balanced fertilizer',
        'Watch for aphids and mites',
        'Keep weeds controlled around plants',
      ],
    },
    'Corn_(maize)___Common_rust_': {
      'name': 'Common Rust',
      'crop': 'Corn (Maize)',
      'severity': 'Severe',
      'description':
          'Common rust is caused by Puccinia sorghi. Circular to elongated, brick-red pustules appear on both leaf surfaces.',
      'treatments': [
        'Apply fungicide (propiconazole or azoxystrobin) at first sign',
        'Ensure balanced nutrition, especially potassium',
        'Remove severely infected leaves',
        'Harvest early if infection is widespread',
      ],
      'prevention': [
        'Plant rust-resistant corn hybrids',
        'Avoid late planting which increases exposure time',
        'Monitor fields regularly during growing season',
        'Rotate with non-host crops',
      ],
    },
    'Apple___Cedar_apple_rust': {
      'name': 'Cedar Apple Rust',
      'crop': 'Apple',
      'severity': 'Mild',
      'description':
          'Caused by Gymnosporangium juniperi-virginianae, this rust appears as orange-yellow spots on leaves in spring.',
      'treatments': [
        'Apply fungicide at pink bud stage through petal fall',
        'Remove nearby cedar/juniper trees if possible',
        'Prune infected twigs from cedars in winter',
      ],
      'prevention': [
        'Plant rust-resistant apple varieties',
        'Remove galls from cedar trees before they release spores',
        'Apply preventive fungicide in early spring',
        'Avoid planting apples near cedar/juniper trees',
      ],
    },
  };

  static final Map<String, dynamic> _defaultInfo = {
    'name': 'Unknown Disease',
    'crop': 'Unknown',
    'severity': 'Unknown',
    'description': 'Disease identified. Please consult an agricultural expert for detailed advice.',
    'treatments': [
      'Consult a local agricultural extension officer',
      'Isolate affected plants to prevent spread',
      'Document the symptoms with photos',
    ],
    'prevention': [
      'Practice crop rotation',
      'Use certified disease-free seeds',
      'Maintain field hygiene',
      'Monitor crops regularly',
    ],
  };

  static PredictionResult buildResult(String diseaseClass, double confidence) {
    final info = _diseaseInfo[diseaseClass] ?? _defaultInfo;

    // Parse crop name from class if not in database
    String crop = info['crop'] as String;
    if (crop == 'Unknown') {
      final parts = diseaseClass.split('___');
      crop = parts.isNotEmpty ? parts[0].replaceAll('_', ' ') : 'Unknown';
    }

    // Parse disease name if not in database
    String name = info['name'] as String;
    if (name == 'Unknown Disease') {
      final parts = diseaseClass.split('___');
      name = parts.length > 1
          ? parts[1].replaceAll('_', ' ')
          : diseaseClass.replaceAll('_', ' ');
      if (name.toLowerCase() == 'healthy') name = 'Healthy';
    }

    return PredictionResult(
      diseaseClass: diseaseClass,
      diseaseName: name,
      crop: crop,
      confidence: confidence,
      severity: info['severity'] as String,
      description: info['description'] as String,
      preventionTips: List<String>.from(info['prevention'] as List),
      date: _formatDate(),
    );
  }

  static String _formatDate() {
    final now = DateTime.now();
    final hour = now.hour > 12 ? now.hour - 12 : now.hour;
    final period = now.hour >= 12 ? 'PM' : 'AM';
    final minute = now.minute.toString().padLeft(2, '0');
    return 'Today, $hour:$minute $period';
  }
}
