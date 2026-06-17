using System;
using System.Threading.Tasks;
using Xunit;
using OptimaFlow.Telemetry.Api.Services;
using OptimaFlow.Telemetry.Shared.Models;
using OptimaFlow.Telemetry.Worker.Services;

namespace OptimaFlow.Telemetry.Tests
{
    public class TelemetryProcessorTests
    {
        [Fact]
        public async Task Ingestion_Writes_To_Channel_Correctly()
        {
            // Arrange
            var channel = new TelemetryProcessingChannel();
            var payload = new TelemetryPayload("PUMP_B9", DateTime.UtcNow, 45.0, 1.2, 0.01, 22.4, 34.05, -118.24);

            // Act
            await channel.EnqueueAsync(payload);

            // Assert
            Assert.Equal(1, channel.QueueCount);
            Assert.Equal(1, channel.OperationalCount);
            Assert.Equal(0, channel.SafetyCount);
            Assert.Equal(0, channel.DiagnosticCount);
        }

        [Fact]
        public async Task Overheating_Telemetry_Triggers_Sre_Action()
        {
            // Arrange
            var channel = new TelemetryProcessingChannel();
            var sre = new SreHealingDiagnostics(channel);
            var payload = new TelemetryPayload("PUMP_MELTDOWN", DateTime.UtcNow, 105.0, 4.5, 0.9, 12.0, 34.05, -118.24);

            // Act
            await channel.EnqueueAsync(payload);

            // Assert correct routing before SRE action
            Assert.Equal(1, channel.QueueCount);
            Assert.Equal(1, channel.SafetyCount);
            Assert.Equal(0, channel.OperationalCount);

            // Act SRE diagnostics evaluation
            await sre.EvaluateIncidentSignatureAsync();

            // Assert capacity scaling has occurred
            Assert.Equal(5000, channel.CurrentCapacity); // SRE has scaled capacity
        }
    }
}
