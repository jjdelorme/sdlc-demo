            // Write into our high-performance Channel asynchronously (non-blocking, sorted by operational intent)
            await _processingChannel.EnqueueAsync(payload);

            return Accepted(new { status = "Buffered", queueDepth = _processingChannel.QueueCount });