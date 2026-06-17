using Microsoft.AspNetCore.Builder;
using Microsoft.Extensions.DependencyInjection;
using Microsoft.Extensions.Hosting;
using OptimaFlow.Telemetry.Api.Services;

var builder = WebApplication.CreateBuilder(args);

// Add services to the container.
builder.Services.AddControllers();
builder.Services.AddSingleton<TelemetryProcessingChannel>();

var app = builder.Build();

app.UseAuthorization();
app.MapControllers();

app.Run();
