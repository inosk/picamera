const express = require('express');
const { spawn } = require('child_process');
const path = require('path');

const app = express();
const port = 5000;

// Serve static files from the "public" directory
app.use(express.static('public'));

app.get('/stream', (req, res) => {
    // Set headers for MJPEG stream
    res.writeHead(200, {
        'Content-Type': 'multipart/x-mixed-replace; boundary=--FRAME--',
        'Connection': 'keep-alive',
        'Cache-Control': 'no-cache, no-store, max-age=0, must-revalidate',
        'Pragma': 'no-cache'
    });

    // Start the camera process
    const cameraCommand = 'libcamera-vid';
    const cameraArgs = [
        '-t', '0',             // Timeout 0 (run forever)
        '--codec', 'mjpeg',      // Output MJPEG codec
        '--inline',           // Insert headers between frames
        '-o', '-',              // Output to stdout
        '--width', '640',      // Video width
        '--height', '480'     // Video height
    ];

    const cameraProcess = spawn(cameraCommand, cameraArgs);

    // Pipe the camera's stdout to the response
    cameraProcess.stdout.pipe(res);

    // Handle client disconnect
    req.on('close', () => {
        console.log('Client disconnected, stopping camera.');
        cameraProcess.kill(); // Important to release the camera
    });

    // Handle camera process errors
    cameraProcess.stderr.on('data', (data) => {
        console.error(`Camera stderr: ${data}`);
    });
});

app.listen(port, () => {
    console.log(`Server started at http://localhost:${port}`);
});
