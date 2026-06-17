using System;
using System.Text.Json.Serialization;

namespace OptimaFlow.Telemetry.Shared.Models
{
    public record TelemetryPayload(
        [property: JsonPropertyName("deviceId")] string DeviceId,
        [property: JsonPropertyName("timestamp")] DateTime Timestamp,
        [property: JsonPropertyName("temperature")] double Temperature,
        [property: JsonPropertyName("pressure")] double Pressure,
        [property: JsonPropertyName("vibration")] double Vibration,
        [property: JsonPropertyName("flowRate")] double FlowRate,
        [property: JsonPropertyName("latitude")] double Latitude,
        [property: JsonPropertyName("longitude")] double Longitude
    );

    [AttributeUsage(AttributeTargets.Property)]
    public class ComplianceRedactedAttribute : Attribute { }

    [JsonSerializable(typeof(TelemetryPayload))]
    public partial class TelemetryJsonContext : JsonSerializerContext { }
}
