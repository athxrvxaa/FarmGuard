class PredictionResult {
  final String diseaseClass;
  final String diseaseName;
  final String crop;
  final double confidence;
  final String severity;
  final String description;
  final List<String> preventionTips;
  final String date;

  PredictionResult({
    required this.diseaseClass,
    required this.diseaseName,
    required this.crop,
    required this.confidence,
    required this.severity,
    required this.description,
    required this.preventionTips,
    required this.date,
  });

  factory PredictionResult.fromMap(Map<String, dynamic> map) {
    return PredictionResult(
      diseaseClass: map['diseaseClass'] ?? '',
      diseaseName: map['diseaseName'] ?? 'Unknown',
      crop: map['crop'] ?? 'Unknown',
      confidence: (map['confidence'] ?? 0.0).toDouble(),
      severity: map['severity'] ?? 'Unknown',
      description: map['description'] ?? '',
      preventionTips: List<String>.from(map['preventionTips'] ?? []),
      date: map['date'] ?? '',
    );
  }

  /// Demo result for testing
  factory PredictionResult.demo() {
    return PredictionResult(
      diseaseClass: 'Tomato___Early_blight',
      diseaseName: 'Early Blight',
      crop: 'Tomato',
      confidence: 0.94,
      severity: 'Moderate',
      description:
          'Early blight is caused by the fungus Alternaria solani. It typically appears as dark brown spots with concentric rings forming a target-like pattern on older leaves.',
      preventionTips: [
        'Rotate crops annually to prevent soil-borne infection',
        'Water plants at the base to keep foliage dry',
        'Remove and destroy infected plant material',
        'Ensure adequate plant spacing for air circulation',
        'Apply mulch to prevent soil splash onto leaves',
      ],
      date: 'Today, 2:30 PM',
    );
  }

  static List<PredictionResult> demoList() {
    return [
      PredictionResult(
        diseaseClass: 'Tomato___Early_blight',
        diseaseName: 'Early Blight',
        crop: 'Tomato',
        confidence: 0.94,
        severity: 'Moderate',
        description: 'Fungal disease causing brown spots with rings.',
        preventionTips: ['Rotate crops', 'Water at base'],
        date: 'Today, 2:30 PM',
      ),
      PredictionResult(
        diseaseClass: 'Pepper___healthy',
        diseaseName: 'Healthy',
        crop: 'Bell Pepper',
        confidence: 0.98,
        severity: 'Healthy',
        description: 'No disease detected. Plant appears healthy.',
        preventionTips: ['Continue regular care', 'Monitor regularly'],
        date: 'Today, 11:14 AM',
      ),
      PredictionResult(
        diseaseClass: 'Apple___Apple_scab',
        diseaseName: 'Apple Scab',
        crop: 'Apple',
        confidence: 0.87,
        severity: 'Mild',
        description: 'Fungal disease causing scab-like lesions on leaves.',
        preventionTips: ['Apply fungicide', 'Prune infected branches'],
        date: 'Yesterday, 4:15 PM',
      ),
      PredictionResult(
        diseaseClass: 'Corn___Common_rust',
        diseaseName: 'Common Rust',
        crop: 'Corn',
        confidence: 0.91,
        severity: 'Severe',
        description: 'Rust pustules visible on both leaf surfaces.',
        preventionTips: ['Apply fungicide immediately', 'Remove infected plants'],
        date: 'Yesterday, 9:00 AM',
      ),
      PredictionResult(
        diseaseClass: 'Potato___Late_blight',
        diseaseName: 'Late Blight',
        crop: 'Potato',
        confidence: 0.89,
        severity: 'Severe',
        description: 'Water-soaked lesions on leaves, highly contagious.',
        preventionTips: [
          'Remove infected plants',
          'Apply copper-based fungicide',
        ],
        date: '2 days ago',
      ),
    ];
  }
}
