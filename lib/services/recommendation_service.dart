import 'disease_database.dart';

class RecommendationService {
  static List<String> getRecommendations(String diseaseClass) {
    final result = DiseaseDatabase.buildResult(diseaseClass, 1.0);
    // Return treatment steps from database
    // (In production, these come from the disease database 'treatments' field)
    return _treatmentsFor(diseaseClass);
  }

  static List<String> _treatmentsFor(String diseaseClass) {
    final Map<String, List<String>> treatments = {
      'Tomato___Early_blight': [
        'Remove and destroy infected lower leaves immediately',
        'Apply fungicide containing chlorothalonil or copper hydroxide',
        'Water at the base of plant, not on foliage',
        'Apply organic mulch around plants to reduce soil splash',
        'Ensure plants have adequate potassium nutrition',
      ],
      'Tomato___Late_blight': [
        'Apply copper-based fungicide or systemic fungicide immediately',
        'Remove all infected plant parts and dispose of in sealed bags',
        'Avoid working in the field when foliage is wet',
        'Increase plant spacing to improve air circulation',
        'Consider destroying severely infected plants entirely',
      ],
      'Potato___Early_blight': [
        'Apply mancozeb or chlorothalonil fungicide at first sign',
        'Remove infected lower foliage and destroy',
        'Apply balanced fertilizer to improve plant vigor',
        'Avoid overhead irrigation — use drip or furrow irrigation',
        'Harvest promptly when tops die back',
      ],
      'Potato___Late_blight': [
        'Apply metalaxyl-based systemic fungicide immediately',
        'Remove and destroy infected haulms before harvest',
        'Do not leave infected tubers in the field',
        'Avoid storing infected tubers with healthy ones',
        'Report severe outbreak to local agricultural authority',
      ],
      'Corn_(maize)___Common_rust_': [
        'Apply propiconazole fungicide at VT/R1 growth stage',
        'Ensure balanced potassium levels in soil',
        'Harvest early if upper canopy is severely affected',
        'Remove crop debris promptly after harvest',
        'Select rust-resistant hybrids for next season',
      ],
      'Apple___Apple_scab': [
        'Apply fungicide (captan or myclobutanil) preventively',
        'Rake and remove fallen leaves to reduce overwintering spores',
        'Thin fruit clusters to reduce humidity in canopy',
        'Prune for open canopy to improve air circulation',
        'Apply dormant copper spray before bud break next season',
      ],
    };

    return treatments[diseaseClass] ?? [
      'Isolate affected plants from healthy ones to prevent spread',
      'Remove and dispose of visibly infected leaves or plant parts',
      'Apply a broad-spectrum fungicide or contact your agronomist',
      'Improve airflow by staking and spacing plants properly',
      'Consult your local agricultural extension service for targeted advice',
    ];
  }
}
