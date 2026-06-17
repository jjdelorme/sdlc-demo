using System;
using System.Threading.Channels;
using System.Threading.Tasks;
using OptimaFlow.Telemetry.Shared.Models;

namespace OptimaFlow.Telemetry.Api.Services
{
    public enum TelemetryIntent
    {
        SafetyCritical,
        Operational,
        Diagnostic
    }

    public class TelemetryProcessingChannel
    {
        private readonly Channel<TelemetryPayload> _safetyChannel;
        private readonly Channel<TelemetryPayload> _operationalChannel;
        private readonly Channel<TelemetryPayload> _diagnosticChannel;
        private int _operationalCapacity = 1000;

        public TelemetryProcessingChannel()
        {
            // Safety-Critical: Always wait to write. Never drop!
            _safetyChannel = Channel.CreateBounded<TelemetryPayload>(new BoundedChannelOptions(1000)
            {
                SingleWriter = false,
                SingleReader = true,
                FullMode = BoundedChannelFullMode.Wait
            });

            // Operational: Standard backpressure. Drop oldest to avoid OOM.
            _operationalChannel = Channel.CreateBounded<TelemetryPayload>(new BoundedChannelOptions(_operationalCapacity)
            {
                SingleWriter = false,
                SingleReader = true,
                FullMode = BoundedChannelFullMode.DropOldest
            });

            // Diagnostic: Droppable. Drop new write on overload.
            _diagnosticChannel = Channel.CreateBounded<TelemetryPayload>(new BoundedChannelOptions(1000)
            {
                SingleWriter = false,
                SingleReader = true,
                FullMode = BoundedChannelFullMode.DropWrite
            });
        }

        public ChannelReader<TelemetryPayload> SafetyReader => _safetyChannel.Reader;
        public ChannelReader<TelemetryPayload> OperationalReader => _operationalChannel.Reader;
        public ChannelReader<TelemetryPayload> DiagnosticReader => _diagnosticChannel.Reader;

        public ChannelWriter<TelemetryPayload> SafetyWriter => _safetyChannel.Writer;
        public ChannelWriter<TelemetryPayload> OperationalWriter => _operationalChannel.Writer;
        public ChannelWriter<TelemetryPayload> DiagnosticWriter => _diagnosticChannel.Writer;

        public int CurrentCapacity => _operationalCapacity;
        public int QueueCount => _safetyChannel.Reader.Count + _operationalChannel.Reader.Count + _diagnosticChannel.Reader.Count;
        
        public int SafetyCount => _safetyChannel.Reader.Count;
        public int OperationalCount => _operationalChannel.Reader.Count;
        public int DiagnosticCount => _diagnosticChannel.Reader.Count;

        public TelemetryIntent Classify(TelemetryPayload payload)
        {
            // Safety Critical if temperature is high or pressure is excessive
            if (payload.Temperature >= 100.0 || payload.Pressure >= 4.0 || payload.Vibration >= 0.8)
            {
                return TelemetryIntent.SafetyCritical;
            }
            // Diagnostic if GPS parameters are standard but flowRate is zero
            if (payload.Latitude != 0 && payload.Longitude != 0 && payload.FlowRate == 0)
            {
                return TelemetryIntent.Diagnostic;
            }
            // Standard performance flow
            return TelemetryIntent.Operational;
        }

        public async ValueTask EnqueueAsync(TelemetryPayload payload)
        {
            var intent = Classify(payload);
            switch (intent)
            {
                case TelemetryIntent.SafetyCritical:
                    if (!_safetyChannel.Writer.TryWrite(payload))
                    {
                        await _safetyChannel.Writer.WriteAsync(payload);
                    }
                    break;
                case TelemetryIntent.Operational:
                    _operationalChannel.Writer.TryWrite(payload);
                    break;
                case TelemetryIntent.Diagnostic:
                    _diagnosticChannel.Writer.TryWrite(payload);
                    break;
            }
        }

        public void AdjustCapacity(int newCapacity)
        {
            _operationalCapacity = newCapacity;
            Console.WriteLine($"[SRE Action] Bounded channel capacity dynamically scaled to {newCapacity}.");
        }
    }
}