        protected override async Task ExecuteAsync(CancellationToken stoppingToken)
        {
            Console.WriteLine("[Worker] Telemetry background processor started with segmented multi-channel ingestion loops.");
            
            var safetyTask = ProcessSafetyChannelAsync(stoppingToken);
            var operationalTask = ProcessOperationalChannelAsync(stoppingToken);
            var diagnosticTask = ProcessDiagnosticChannelAsync(stoppingToken);

            await Task.WhenAll(safetyTask, operationalTask, diagnosticTask);
        }

        private async Task ProcessSafetyChannelAsync(CancellationToken stoppingToken)
        {
            await foreach (var telemetry in _processingChannel.SafetyReader.ReadAllAsync(stoppingToken))
            {
                try
                {
                    // Safety-critical messages always bypass standard checks and trigger alerts immediately
                    TriggerThermalInterlockAlarm(telemetry);
                }
                catch (Exception ex)
                {
                    Console.WriteLine($"[Safety Worker Error] {ex.Message}");
                }
            }
        }

        private async Task ProcessOperationalChannelAsync(CancellationToken stoppingToken)
        {
            await foreach (var telemetry in _processingChannel.OperationalReader.ReadAllAsync(stoppingToken))
            {
                try
                {
                    // Real-time Anomaly Check for standard streams (just in case)
                    if (telemetry.Temperature >= MaxSafeTemperature)
                    {
                        TriggerThermalInterlockAlarm(telemetry);
                    }
                    else
                    {
                        // Process normal telemetry block
                        // Console.WriteLine($"[Operational Process] Device: {telemetry.DeviceId} - Temp: {telemetry.Temperature}°C");
                    }
                }
                catch (Exception ex)
                {
                    Console.WriteLine($"[Operational Worker Error] {ex.Message}");
                }
            }
        }

        private async Task ProcessDiagnosticChannelAsync(CancellationToken stoppingToken)
        {
            await foreach (var telemetry in _processingChannel.DiagnosticReader.ReadAllAsync(stoppingToken))
            {
                try
                {
                    // Mask and write diagnostic telemetry block
                    // Console.WriteLine($"[Diagnostic Process] Device: {telemetry.DeviceId} - Log audited");
                }
                catch (Exception ex)
                {
                    Console.WriteLine($"[Diagnostic Worker Error] {ex.Message}");
                }
            }
        }

        private void TriggerThermalInterlockAlarm(TelemetryPayload payload)
        {
            Console.ForegroundColor = ConsoleColor.Red;
            Console.WriteLine($"!!! [CRITICAL ALARM] OVERHEATING ANOMALY DETECTED !!!");
            Console.WriteLine($"Device: {payload.DeviceId} is melting at {payload.Temperature}°C! Triggering shutdown valve.");
            Console.ResetColor();
        }