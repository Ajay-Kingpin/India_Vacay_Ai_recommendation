import 'package:flutter_test/flutter_test.dart';
import 'package:mockito/mockito.dart';
import 'package:mockito/annotations.dart';
import 'package:speech_to_text/speech_to_text.dart';
import 'package:flutter_tts/flutter_tts.dart';
import 'package:record/record.dart';
import 'package:permission_handler/permission_handler.dart';

import 'package:wandering_wheels_india_advanced/services/voice_service.dart';

import 'test_voice_service.mocks.dart';

@GenerateMocks([
  SpeechToText,
  FlutterTts,
  AudioRecorder,
])
void main() {
  group('VoiceService Tests', () {
    late VoiceService voiceService;
    late MockSpeechToText mockSpeechToText;
    late MockFlutterTts mockFlutterTts;
    late MockAudioRecorder mockAudioRecorder;

    setUp(() {
      voiceService = VoiceService();
      mockSpeechToText = MockSpeechToText();
      mockFlutterTts = MockFlutterTts();
      mockAudioRecorder = MockAudioRecorder();
    });

    group('Initialization', () {
      test('should initialize successfully with permissions granted', () async {
        // Arrange
        when(mockSpeechToText.initialize(
          onError: anyNamed('onError'),
          onStatus: anyNamed('onStatus'),
        )).thenAnswer((_) async => true);
        
        when(mockFlutterTts.setLanguage(any)).thenAnswer((_) async {});
        when(mockFlutterTts.setSpeechRate(any)).thenAnswer((_) async {});
        when(mockFlutterTts.setVolume(any)).thenAnswer((_) async {});
        when(mockFlutterTts.setPitch(any)).thenAnswer((_) async {});
        
        when(Permission.microphone.request()).thenAnswer((_) async => PermissionStatus.granted);
        when(Permission.speech.request()).thenAnswer((_) async => PermissionStatus.granted);

        // Act
        await voiceService.initialize();

        // Assert
        expect(voiceService.isInitialized, isTrue);
        verify(mockSpeechToText.initialize(
          onError: anyNamed('onError'),
          onStatus: anyNamed('onStatus'),
        )).called(1);
      });

      test('should handle initialization failure gracefully', () async {
        // Arrange
        when(mockSpeechToText.initialize(
          onError: anyNamed('onError'),
          onStatus: anyNamed('onStatus'),
        )).thenAnswer((_) async => false);
        
        when(Permission.microphone.request()).thenAnswer((_) async => PermissionStatus.granted);

        // Act & Assert
        expect(() async => await voiceService.initialize(), throwsException);
      });

      test('should handle permission denial', () async {
        // Arrange
        when(Permission.microphone.request()).thenAnswer((_) async => PermissionStatus.denied);

        // Act & Assert
        expect(() async => await voiceService.initialize(), throwsException);
      });
    });

    group('Speech Recognition', () {
      setUp(() async {
        when(mockSpeechToText.initialize(
          onError: anyNamed('onError'),
          onStatus: anyNamed('onStatus'),
        )).thenAnswer((_) async => true);
        when(mockFlutterTts.setLanguage(any)).thenAnswer((_) async {});
        when(mockFlutterTts.setSpeechRate(any)).thenAnswer((_) async {});
        when(mockFlutterTts.setVolume(any)).thenAnswer((_) async {});
        when(mockFlutterTts.setPitch(any)).thenAnswer((_) async {});
        when(Permission.microphone.request()).thenAnswer((_) async => PermissionStatus.granted);
        when(Permission.speech.request()).thenAnswer((_) async => PermissionStatus.granted);
        
        await voiceService.initialize();
      });

      test('should start listening successfully', () async {
        // Arrange
        when(mockSpeechToText.listen(
          onResult: anyNamed('onResult'),
          listenFor: anyNamed('listenFor'),
          pauseFor: anyNamed('pauseFor'),
          partialResults: anyNamed('partialResults'),
          localeId: anyNamed('localeId'),
          cancelOnError: anyNamed('cancelOnError'),
          listenMode: anyNamed('listenMode'),
        )).thenAnswer((_) {});

        // Act
        final result = await voiceService.startListening();

        // Assert
        expect(result, isTrue);
        expect(voiceService.isListening, isTrue);
        verify(mockSpeechToText.listen(
          onResult: anyNamed('onResult'),
          listenFor: anyNamed('listenFor'),
          pauseFor: anyNamed('pauseFor'),
          partialResults: anyNamed('partialResults'),
          localeId: anyNamed('localeId'),
          cancelOnError: anyNamed('cancelOnError'),
          listenMode: anyNamed('listenMode'),
        )).called(1);
      });

      test('should not start listening if already listening', () async {
        // Arrange
        when(mockSpeechToText.listen(any)).thenAnswer((_) {});
        await voiceService.startListening();

        // Act
        final result = await voiceService.startListening();

        // Assert
        expect(result, isFalse);
        expect(voiceService.isListening, isTrue);
      });

      test('should stop listening successfully', () async {
        // Arrange
        when(mockSpeechToText.listen(any)).thenAnswer((_) {});
        when(mockSpeechToText.stop()).thenAnswer((_) {});
        await voiceService.startListening();

        // Act
        await voiceService.stopListening();

        // Assert
        expect(voiceService.isListening, isFalse);
        verify(mockSpeechToText.stop()).called(1);
      });

      test('should cancel listening successfully', () async {
        // Arrange
        when(mockSpeechToText.listen(any)).thenAnswer((_) {});
        when(mockSpeechToText.cancel()).thenAnswer((_) {});
        await voiceService.startListening();

        // Act
        await voiceService.cancelListening();

        // Assert
        expect(voiceService.isListening, isFalse);
        verify(mockSpeechToText.cancel()).called(1);
      });

      test('should handle speech result callback', () async {
        // Arrange
        String? capturedResult;
        voiceService.setCallbacks(onSpeechResult: (result) {
          capturedResult = result;
        });

        when(mockSpeechToText.listen(
          onResult: anyNamed('onResult'),
          listenFor: anyNamed('listenFor'),
          pauseFor: anyNamed('pauseFor'),
          partialResults: anyNamed('partialResults'),
          localeId: anyNamed('localeId'),
          cancelOnError: anyNamed('cancelOnError'),
          listenMode: anyNamed('listenMode'),
        )).thenAnswer((_) {
          // Simulate speech result
          final onResult = verify(mockSpeechToText.listen(
            onResult: captureAnyNamed('onResult'),
            listenFor: anyNamed('listenFor'),
            pauseFor: anyNamed('pauseFor'),
            partialResults: anyNamed('partialResults'),
            localeId: anyNamed('localeId'),
            cancelOnError: anyNamed('cancelOnError'),
            listenMode: anyNamed('listenMode'),
          )).captured.args.first;
          
          final mockResult = SpeechRecognitionResult(
            recognizedWords: 'Hello world',
            confidence: 0.9,
          );
          onResult(mockResult);
        });

        // Act
        await voiceService.startListening();

        // Assert
        expect(capturedResult, equals('Hello world'));
      });
    });

    group('Text to Speech', () {
      setUp(() async {
        when(mockSpeechToText.initialize(
          onError: anyNamed('onError'),
          onStatus: anyNamed('onStatus'),
        )).thenAnswer((_) async => true);
        when(mockFlutterTts.setLanguage(any)).thenAnswer((_) async {});
        when(mockFlutterTts.setSpeechRate(any)).thenAnswer((_) async {});
        when(mockFlutterTts.setVolume(any)).thenAnswer((_) async {});
        when(mockFlutterTts.setPitch(any)).thenAnswer((_) async {});
        when(Permission.microphone.request()).thenAnswer((_) async => PermissionStatus.granted);
        when(Permission.speech.request()).thenAnswer((_) async => PermissionStatus.granted);
        
        await voiceService.initialize();
      });

      test('should speak text successfully', () async {
        // Arrange
        const text = 'Hello world';
        when(mockFlutterTts.speak(text)).thenAnswer((_) {});

        // Act
        final result = await voiceService.speak(text);

        // Assert
        expect(result, isTrue);
        verify(mockFlutterTts.speak(text)).called(1);
      });

      test('should not speak empty text', () async {
        // Act
        final result = await voiceService.speak('');

        // Assert
        expect(result, isFalse);
        verifyNever(mockFlutterTts.speak(any));
      });

      test('should stop speaking successfully', () async {
        // Arrange
        when(mockFlutterTts.speak(any)).thenAnswer((_) {});
        when(mockFlutterTts.stop()).thenAnswer((_) {});
        await voiceService.speak('test');

        // Act
        await voiceService.stopSpeaking();

        // Assert
        verify(mockFlutterTts.stop()).called(1);
      });

      test('should pause speaking successfully', () async {
        // Arrange
        when(mockFlutterTts.speak(any)).thenAnswer((_) {});
        when(mockFlutterTts.pause()).thenAnswer((_) {});
        await voiceService.speak('test');

        // Act
        await voiceService.pauseSpeaking();

        // Assert
        verify(mockFlutterTts.pause()).called(1);
      });

      test('should resume speaking successfully', () async {
        // Arrange
        when(mockFlutterTts.resume()).thenAnswer((_) {});

        // Act
        await voiceService.resumeSpeaking();

        // Assert
        verify(mockFlutterTts.resume()).called(1);
      });
    });

    group('Voice Settings', () {
      setUp(() async {
        when(mockSpeechToText.initialize(
          onError: anyNamed('onError'),
          onStatus: anyNamed('onStatus'),
        )).thenAnswer((_) async => true);
        when(mockFlutterTts.setLanguage(any)).thenAnswer((_) async {});
        when(mockFlutterTts.setSpeechRate(any)).thenAnswer((_) async {});
        when(mockFlutterTts.setVolume(any)).thenAnswer((_) async {});
        when(mockFlutterTts.setPitch(any)).thenAnswer((_) async {});
        when(Permission.microphone.request()).thenAnswer((_) async => PermissionStatus.granted);
        when(Permission.speech.request()).thenAnswer((_) async => PermissionStatus.granted);
        
        await voiceService.initialize();
      });

      test('should set speech rate successfully', () async {
        // Arrange
        const rate = 1.5;
        when(mockFlutterTts.setSpeechRate(rate)).thenAnswer((_) {});

        // Act
        final result = await voiceService.setSpeechRate(rate);

        // Assert
        expect(result, isTrue);
        expect(voiceService.speechRate, equals(rate));
        verify(mockFlutterTts.setSpeechRate(rate)).called(1);
      });

      test('should clamp speech rate to valid range', () async {
        // Arrange
        const invalidRate = 5.0; // Above max of 2.0
        when(mockFlutterTts.setSpeechRate(2.0)).thenAnswer((_) {});

        // Act
        final result = await voiceService.setSpeechRate(invalidRate);

        // Assert
        expect(result, isTrue);
        expect(voiceService.speechRate, equals(2.0));
        verify(mockFlutterTts.setSpeechRate(2.0)).called(1);
      });

      test('should set speech volume successfully', () async {
        // Arrange
        const volume = 0.8;
        when(mockFlutterTts.setVolume(volume)).thenAnswer((_) {});

        // Act
        final result = await voiceService.setSpeechVolume(volume);

        // Assert
        expect(result, isTrue);
        expect(voiceService.speechVolume, equals(volume));
        verify(mockFlutterTts.setVolume(volume)).called(1);
      });

      test('should clamp speech volume to valid range', () async {
        // Arrange
        const invalidVolume = 1.5; // Above max of 1.0
        when(mockFlutterTts.setVolume(1.0)).thenAnswer((_) {});

        // Act
        final result = await voiceService.setSpeechVolume(invalidVolume);

        // Assert
        expect(result, isTrue);
        expect(voiceService.speechVolume, equals(1.0));
        verify(mockFlutterTts.setVolume(1.0)).called(1);
      });

      test('should set speech pitch successfully', () async {
        // Arrange
        const pitch = 1.2;
        when(mockFlutterTts.setPitch(pitch)).thenAnswer((_) {});

        // Act
        final result = await voiceService.setSpeechPitch(pitch);

        // Assert
        expect(result, isTrue);
        expect(voiceService.speechPitch, equals(pitch));
        verify(mockFlutterTts.setPitch(pitch)).called(1);
      });

      test('should set language successfully', () async {
        // Arrange
        const language = 'hi-IN';
        when(mockFlutterTts.setLanguage(language)).thenAnswer((_) {});

        // Act
        final result = await voiceService.setLanguage(language);

        // Assert
        expect(result, isTrue);
        expect(voiceService.voiceLanguage, equals(language));
        verify(mockFlutterTts.setLanguage(language)).called(1);
      });

      test('should get available languages', () async {
        // Arrange
        final languages = ['en-US', 'hi-IN', 'ta-IN'];
        when(mockFlutterTts.getLanguages).thenAnswer((_) async => languages);

        // Act
        final result = await voiceService.getAvailableLanguages();

        // Assert
        expect(result, equals(languages));
        verify(mockFlutterTts.getLanguages).called(1);
      });

      test('should get available voices', () async {
        // Arrange
        final voices = [
          Voice(name: 'English', locale: 'en-US'),
          Voice(name: 'Hindi', locale: 'hi-IN'),
        ];
        when(mockFlutterTts.getVoices).thenAnswer((_) async => voices);

        // Act
        final result = await voiceService.getAvailableVoices();

        // Assert
        expect(result, equals(['English', 'Hindi']));
        verify(mockFlutterTts.getVoices).called(1);
      });

      test('should reset to defaults', () async {
        // Arrange
        when(mockFlutterTts.setSpeechRate(1.0)).thenAnswer((_) {});
        when(mockFlutterTts.setVolume(1.0)).thenAnswer((_) {});
        when(mockFlutterTts.setPitch(1.0)).thenAnswer((_) {});
        when(mockFlutterTts.setLanguage('en-US')).thenAnswer((_) {});

        // Act
        await voiceService.resetToDefaults();

        // Assert
        expect(voiceService.speechRate, equals(1.0));
        expect(voiceService.speechVolume, equals(1.0));
        expect(voiceService.speechPitch, equals(1.0));
        expect(voiceService.voiceLanguage, equals('en-US'));
        
        verify(mockFlutterTts.setSpeechRate(1.0)).called(1);
        verify(mockFlutterTts.setVolume(1.0)).called(1);
        verify(mockFlutterTts.setPitch(1.0)).called(1);
        verify(mockFlutterTts.setLanguage('en-US')).called(1);
      });
    });

    group('Audio Recording', () {
      setUp(() async {
        when(mockSpeechToText.initialize(
          onError: anyNamed('onError'),
          onStatus: anyNamed('onStatus'),
        )).thenAnswer((_) async => true);
        when(mockFlutterTts.setLanguage(any)).thenAnswer((_) async {});
        when(mockFlutterTts.setSpeechRate(any)).thenAnswer((_) async {});
        when(mockFlutterTts.setVolume(any)).thenAnswer((_) async {});
        when(mockFlutterTts.setPitch(any)).thenAnswer((_) async {});
        when(Permission.microphone.request()).thenAnswer((_) async => PermissionStatus.granted);
        when(Permission.speech.request()).thenAnswer((_) async => PermissionStatus.granted);
        
        await voiceService.initialize();
      });

      test('should start recording successfully', () async {
        // Arrange
        when(mockAudioRecorder.hasPermission()).thenAnswer((_) async => true);
        when(mockAudioRecorder.start()).thenAnswer((_) {});

        // Act
        final result = await voiceService.startRecording();

        // Assert
        expect(result, isTrue);
        verify(mockAudioRecorder.start()).called(1);
      });

      test('should handle recording permission denied', () async {
        // Arrange
        when(mockAudioRecorder.hasPermission()).thenAnswer((_) async => false);

        // Act
        final result = await voiceService.startRecording();

        // Assert
        expect(result, isFalse);
        verifyNever(mockAudioRecorder.start());
      });

      test('should stop recording successfully', () async {
        // Arrange
        const filePath = '/path/to/recording.wav';
        when(mockAudioRecorder.hasPermission()).thenAnswer((_) async => true);
        when(mockAudioRecorder.start()).thenAnswer((_) {});
        when(mockAudioRecorder.stop()).thenAnswer((_) async => filePath);

        // Act
        await voiceService.startRecording();
        final result = await voiceService.stopRecording();

        // Assert
        expect(result, equals(filePath));
        verify(mockAudioRecorder.stop()).called(1);
      });
    });

    group('Voice Settings and State', () {
      test('should get voice settings', () async {
        // Arrange
        when(mockSpeechToText.initialize(
          onError: anyNamed('onError'),
          onStatus: anyNamed('onStatus'),
        )).thenAnswer((_) async => true);
        when(mockFlutterTts.setLanguage(any)).thenAnswer((_) async {});
        when(mockFlutterTts.setSpeechRate(any)).thenAnswer((_) async {});
        when(mockFlutterTts.setVolume(any)).thenAnswer((_) async {});
        when(mockFlutterTts.setPitch(any)).thenAnswer((_) async {});
        when(mockFlutterTts.getLanguages).thenAnswer((_) async => ['en-US', 'hi-IN']);
        when(mockFlutterTts.getVoices).thenAnswer((_) async => [
          Voice(name: 'English', locale: 'en-US'),
        ]);
        when(Permission.microphone.request()).thenAnswer((_) async => PermissionStatus.granted);
        when(Permission.speech.request()).thenAnswer((_) async => PermissionStatus.granted);

        await voiceService.initialize();

        // Act
        final settings = await voiceService.getVoiceSettings();

        // Assert
        expect(settings['speechRate'], isA<double>());
        expect(settings['speechVolume'], isA<double>());
        expect(settings['speechPitch'], isA<double>());
        expect(settings['voiceLanguage'], isA<String>());
        expect(settings['isInitialized'], isTrue);
        expect(settings['isListening'], isA<bool>());
        expect(settings['isSpeaking'], isA<bool>());
        expect(settings['availableLanguages'], isA<List<String>>());
        expect(settings['availableVoices'], isA<List<String>>());
      });

      test('should set callbacks correctly', () {
        // Arrange
        String? speechResult;
        String? speechError;
        bool speechStarted = false;
        bool speechEnded = false;
        bool speakingStarted = false;
        bool speakingEnded = false;

        // Act
        voiceService.setCallbacks(
          onSpeechResult: (result) => speechResult = result,
          onSpeechError: (error) => speechError = error,
          onSpeechStart: () => speechStarted = true,
          onSpeechEnd: () => speechEnded = true,
          onSpeakingStart: () => speakingStarted = true,
          onSpeakingEnd: () => speakingEnded = true,
        );

        // Simulate callbacks
        voiceService.onSpeechResult?.call('test result');
        voiceService.onSpeechError?.call('test error');
        voiceService.onSpeechStart?.call();
        voiceService.onSpeechEnd?.call();
        voiceService.onSpeakingStart?.call();
        voiceService.onSpeakingEnd?.call();

        // Assert
        expect(speechResult, equals('test result'));
        expect(speechError, equals('test error'));
        expect(speechStarted, isTrue);
        expect(speechEnded, isTrue);
        expect(speakingStarted, isTrue);
        expect(speakingEnded, isTrue);
      });
    });

    group('Error Handling', () {
      setUp(() async {
        when(mockSpeechToText.initialize(
          onError: anyNamed('onError'),
          onStatus: anyNamed('onStatus'),
        )).thenAnswer((_) async => true);
        when(mockFlutterTts.setLanguage(any)).thenAnswer((_) async {});
        when(mockFlutterTts.setSpeechRate(any)).thenAnswer((_) async {});
        when(mockFlutterTts.setVolume(any)).thenAnswer((_) async {});
        when(mockFlutterTts.setPitch(any)).thenAnswer((_) async {});
        when(Permission.microphone.request()).thenAnswer((_) async => PermissionStatus.granted);
        when(Permission.speech.request()).thenAnswer((_) async => PermissionStatus.granted);
        
        await voiceService.initialize();
      });

      test('should handle speech recognition errors', () async {
        // Arrange
        String? capturedError;
        voiceService.setCallbacks(onSpeechError: (error) => capturedError = error);

        when(mockSpeechToText.listen(
          onResult: anyNamed('onResult'),
          listenFor: anyNamed('listenFor'),
          pauseFor: anyNamed('pauseFor'),
          partialResults: anyNamed('partialResults'),
          localeId: anyNamed('localeId'),
          cancelOnError: anyNamed('cancelOnError'),
          listenMode: anyNamed('listenMode'),
        )).thenAnswer((_) {
          final onError = verify(mockSpeechToText.listen(
            onError: captureAnyNamed('onError'),
            onResult: anyNamed('onResult'),
            listenFor: anyNamed('listenFor'),
            pauseFor: anyNamed('pauseFor'),
            partialResults: anyNamed('partialResults'),
            localeId: anyNamed('localeId'),
            cancelOnError: anyNamed('cancelOnError'),
            listenMode: anyNamed('listenMode'),
          )).captured.args.named['onError'];
          
          onError(SpeechRecognitionError(errorMsg: 'Test error', permanent: false));
        });

        // Act
        await voiceService.startListening();

        // Assert
        expect(capturedError, equals('Test error'));
      });

      test('should handle TTS errors', () async {
        // Arrange
        when(mockFlutterTts.speak(any)).thenThrow(Exception('TTS Error'));

        // Act
        final result = await voiceService.speak('test');

        // Assert
        expect(result, isFalse);
      });
    });

    group('Disposal', () {
      test('should dispose resources correctly', () async {
        // Arrange
        when(mockSpeechToText.initialize(
          onError: anyNamed('onError'),
          onStatus: anyNamed('onStatus'),
        )).thenAnswer((_) async => true);
        when(mockFlutterTts.setLanguage(any)).thenAnswer((_) async {});
        when(mockFlutterTts.setSpeechRate(any)).thenAnswer((_) async {});
        when(mockFlutterTts.setVolume(any)).thenAnswer((_) async {});
        when(mockFlutterTts.setPitch(any)).thenAnswer((_) async {});
        when(Permission.microphone.request()).thenAnswer((_) async => PermissionStatus.granted);
        when(Permission.speech.request()).thenAnswer((_) async => PermissionStatus.granted);
        when(mockSpeechToText.stop()).thenAnswer((_) {});
        when(mockFlutterTts.stop()).thenAnswer((_) {});
        when(mockAudioRecorder.dispose()).thenAnswer((_) {});

        await voiceService.initialize();

        // Act
        voiceService.dispose();

        // Assert
        expect(voiceService.isInitialized, isFalse);
        expect(voiceService.isListening, isFalse);
        expect(voiceService.isSpeaking, isFalse);
      });
    });
  });
}
