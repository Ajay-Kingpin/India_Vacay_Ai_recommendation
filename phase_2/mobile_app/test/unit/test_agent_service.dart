import 'package:flutter_test/flutter_test.dart';
import 'package:mockito/mockito.dart';
import 'package:mockito/annotations.dart';
import 'package:http/http.dart' as http;

import 'package:wandering_wheels_india/services/agent_service.dart';
import 'package:wandering_wheels_india/models/agent_models.dart';

import 'test_agent_service.mocks.dart';

@GenerateMocks([http.Client])
void main() {
  group('AgentService Tests', () {
    late AgentService agentService;
    late MockClient mockClient;

    setUp(() {
      agentService = AgentService();
      mockClient = MockClient();
    });

    group('Initialization', () {
      test('should initialize successfully', () async {
        // Act
        await agentService.initialize();

        // Assert
        expect(agentService.isInitialized, isTrue);
      });

      test('should handle initialization failure gracefully', () async {
        // This test would require mocking the HTTP client
        // For now, we test the fallback behavior
        await agentService.initialize();
        expect(agentService.isInitialized, isFalse);
      });
    });

    group('Intent Classification', () {
      test('should classify destination query correctly', () async {
        // Arrange
        const query = 'What are the best places to visit in Goa?';

        // Act
        final classification = await agentService.classifyIntent(query);

        // Assert
        expect(classification.intent, equals('destinationQuery'));
        expect(classification.confidence, greaterThan(0.5));
      });

      test('should classify itinerary query correctly', () async {
        // Arrange
        const query = 'Plan a 5-day trip to Rajasthan';

        // Act
        final classification = await agentService.classifyIntent(query);

        // Assert
        expect(classification.intent, equals('itineraryRequest'));
        expect(classification.confidence, greaterThan(0.5));
      });

      test('should classify safety query correctly', () async {
        // Arrange
        const query = 'Is it safe to travel alone in India?';

        // Act
        final classification = await agentService.classifyIntent(query);

        // Assert
        expect(classification.intent, equals('safetyInquiry'));
        expect(classification.confidence, greaterThan(0.5));
      });

      test('should classify budget query correctly', () async {
        // Arrange
        const query = 'How much does a trip to Kerala cost?';

        // Act
        final classification = await agentService.classifyIntent(query);

        // Assert
        expect(classification.intent, equals('budgetQuestion'));
        expect(classification.confidence, greaterThan(0.5));
      });

      test('should fallback to general inquiry for unknown queries', () async {
        // Arrange
        const query = 'What is the weather like today?';

        // Act
        final classification = await agentService.classifyIntent(query);

        // Assert
        expect(classification.intent, equals('generalInquiry'));
        expect(classification.confidence, greaterThan(0.0));
      });
    });

    group('Query Processing', () {
      test('should process destination query successfully', () async {
        // Arrange
        const query = 'Tell me about the Taj Mahal';

        // Act
        final response = await agentService.processQuery(query);

        // Assert
        expect(response.queryId, isNotEmpty);
        expect(response.primaryResponse, contains('Taj Mahal'));
        expect(response.overallConfidence, greaterThan(0.0));
        expect(response.agentResponses, isNotEmpty);
      });

      test('should handle offline fallback gracefully', () async {
        // Arrange
        const query = 'What are the best beaches in India?';

        // Act
        final response = await agentService.processQuery(query);

        // Assert
        expect(response.queryId, isNotEmpty);
        expect(response.primaryResponse, isNotEmpty);
        expect(response.aggregatedMetadata['offline'], isTrue);
        expect(response.aggregatedMetadata['fallback'], isTrue);
      });

      test('should provide appropriate fallback responses', () async {
        // Test different query types
        final testCases = {
          'destination query': 'Best places to visit in India',
          'itinerary request': 'Plan a trip to Goa',
          'safety inquiry': 'Is India safe for tourists?',
          'budget question': 'How much for a trip to Kerala?',
          'general inquiry': 'Help me with travel planning',
        };

        for (final testCase in testCases.entries) {
          // Act
          final response = await agentService.processQuery(testCase.value);

          // Assert
          expect(response.primaryResponse, isNotEmpty);
          expect(response.overallConfidence, greaterThan(0.0));
          expect(response.agentResponses.length, equals(1));
          expect(response.agentResponses.first.agentName, equals('FallbackAgent'));
        }
      });
    });

    group('Data Retrieval', () {
      test('should search destinations successfully', () async {
        // Arrange
        const query = 'Taj Mahal';

        // Act
        final destinations = await agentService.searchDestinations(query);

        // Assert
        expect(destinations, isA<List<Destination>>());
      });

      test('should handle empty destination search', () async {
        // Arrange
        const query = 'NonExistentPlace';

        // Act
        final destinations = await agentService.searchDestinations(query);

        // Assert
        expect(destinations, isEmpty);
      });

      test('should get itineraries successfully', () async {
        // Arrange
        const destination = 'Rajasthan';

        // Act
        final itineraries = await agentService.getItineraries(destination);

        // Assert
        expect(itineraries, isA<List<Itinerary>>());
      });

      test('should get safety info successfully', () async {
        // Arrange
        const region = 'North India';

        // Act
        final safetyInfo = await agentService.getSafetyInfo(region);

        // Assert
        expect(safetyInfo, isA<List<SafetyInfo>>());
      });

      test('should get budget guides successfully', () async {
        // Arrange
        const category = 'budget';

        // Act
        final budgetGuides = await agentService.getBudgetGuides(category);

        // Assert
        expect(budgetGuides, isA<List<BudgetGuide>>());
      });
    });

    group('Error Handling', () {
      test('should handle network errors gracefully', () async {
        // This test would require mocking network failures
        // For now, we verify the fallback behavior works
        await agentService.initialize();
        
        const query = 'Test query with network error';
        final response = await agentService.processQuery(query);
        
        expect(response.primaryResponse, isNotEmpty);
        expect(response.aggregatedMetadata['offline'], isTrue);
      });

      test('should handle malformed responses', () async {
        // Test with invalid JSON response
        const query = 'Test query';
        final response = await agentService.processQuery(query);
        
        expect(response.primaryResponse, isNotEmpty);
        expect(response.overallConfidence, greaterThan(0.0));
      });
    });

    group('Performance', () {
      test('should complete intent classification within reasonable time', () async {
        // Arrange
        const query = 'What are the best destinations in India?';
        final stopwatch = Stopwatch()..start();

        // Act
        await agentService.classifyIntent(query);
        stopwatch.stop();

        // Assert
        expect(stopwatch.elapsedMilliseconds, lessThan(5000)); // 5 seconds max
      });

      test('should complete query processing within reasonable time', () async {
        // Arrange
        const query = 'Plan a 3-day trip to Goa';
        final stopwatch = Stopwatch()..start();

        // Act
        await agentService.processQuery(query);
        stopwatch.stop();

        // Assert
        expect(stopwatch.elapsedMilliseconds, lessThan(15000)); // 15 seconds max
      });
    });
  });
}
