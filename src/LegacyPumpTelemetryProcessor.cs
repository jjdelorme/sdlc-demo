using System;
using System.Threading;

namespace OptimaFlow.Telemetry.Legacy
{
    /// <summary>
    /// Legacy Telemetry Processor representing the bottlenecked C# 7 synchronous code.
    /// Suffers from heavy synchronization locks, blocking database writes, and high-allocation parsing.
    /// </summary>
    public class LegacyPumpTelemetryProcessor
    {
        private static readonly object _dbLock = new object();
        private readonly string _dbConnection;

        public LegacyPumpTelemetryProcessor(string dbConnection)
        {
            _dbConnection = dbConnection ?? throw new ArgumentNullException(nameof(dbConnection));
        }

        public void ProcessTelemetry(string rawJson)
        {
            // Lock on a single object, causing severe bottlenecking under high sensor frequency (TCK-1092, TCK-1201)
            lock (_dbLock)
            {
                // Synchronous blocking database call under static lock
                Thread.Sleep(50); // Simulates 50ms latency of writing to legacy SQL tables
                
                // Heavy allocations and string splitting instead of zero-allocation span parsing
                string[] parts = rawJson.Split(new[] { ',', '{', '}', '"', ':' }, StringSplitOptions.RemoveEmptyEntries);
                
                Console.WriteLine($"[LEGACY SYNC] Processed telemetry packet: {parts.Length} tokens extracted. DB synchronized lock held.");
            }
        }
    }
}
