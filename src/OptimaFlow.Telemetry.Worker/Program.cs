using Microsoft.Extensions.DependencyInjection;
using Microsoft.Extensions.Hosting;
using OptimaFlow.Telemetry.Api.Services;
using OptimaFlow.Telemetry.Worker.Workers;
using OptimaFlow.Telemetry.Worker.Services;

var builder = Host.CreateApplicationBuilder(args);

builder.Services.AddSingleton<TelemetryProcessingChannel>();
builder.Services.AddSingleton<SreHealingDiagnostics>();
builder.Services.AddHostedService<TelemetryProcessorWorker>();

var host = builder.Build();
host.Run();
