import 'dart:io';
import 'package:tflite_flutter/tflite_flutter.dart';
import 'package:image/image.dart' as img;
import '../models/prediction_result.dart';
import 'disease_database.dart';

class DiseaseDetector {
  static Interpreter? _interpreter;
  static const int _inputSize = 224;
  static const int _numClasses = 38; // PlantVillage classes

  /// Load or reuse the TFLite model
  static Future<Interpreter> _loadInterpreter() async {
    if (_interpreter != null) return _interpreter!;
    _interpreter = await Interpreter.fromAsset('assets/models/plant_disease_model.tflite');
    return _interpreter!;
  }

  /// Preprocess image: resize to 224x224 and normalize to [0,1]
  List<List<List<List<double>>>> _preprocessImage(File imageFile) {
    final bytes = imageFile.readAsBytesSync();
    final rawImage = img.decodeImage(bytes)!;
    final resized = img.copyResize(rawImage, width: _inputSize, height: _inputSize);

    // Shape: [1, 224, 224, 3]
    final input = List.generate(
      1,
      (_) => List.generate(
        _inputSize,
        (y) => List.generate(
          _inputSize,
          (x) {
            final pixel = resized.getPixel(x, y);
            return [
              img.getRed(pixel) / 255.0,
              img.getGreen(pixel) / 255.0,
              img.getBlue(pixel) / 255.0,
            ];
          },
        ),
      ),
    );
    return input;
  }

  /// Run inference and return a [PredictionResult]
  Future<PredictionResult> predict(File imageFile) async {
    try {
      final interpreter = await _loadInterpreter();
      final input = _preprocessImage(imageFile);
      final output = List.filled(_numClasses, 0.0).reshape([1, _numClasses]);

      interpreter.run(input, output);

      final scores = output[0] as List<double>;
      final maxIdx = scores.indexOf(scores.reduce((a, b) => a > b ? a : b));
      final confidence = scores[maxIdx];
      final diseaseClass = DiseaseDatabase.classes[maxIdx];

      return DiseaseDatabase.buildResult(diseaseClass, confidence);
    } catch (e) {
      // If model not yet available, return mock result
      await Future.delayed(const Duration(seconds: 2));
      return PredictionResult.demo();
    }
  }
}
