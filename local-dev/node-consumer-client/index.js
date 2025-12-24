const io = require('socket.io-client');
const axios = require('axios');
const https = require('https');
const http = require('http');

// Get server URL, Socket.IO endpoint, namespace, and duration from command-line arguments
const serverUrl = process.argv[2] || 'http://localhost:3000';
const channel = process.argv[3] || '/';
const duration = parseInt(process.argv[4], 10) || 0; // duration in seconds
const apiPath = process.argv[5] || '/api';
const socketIoEndpoint = process.argv[6] || '/socket.io';

const isHttps = serverUrl.includes(':443') || serverUrl.startsWith('https');
const agent = isHttps ? new https.Agent({ rejectUnauthorized: false }) : new http.Agent();

async function createChannelIfNotExists() {
  if (channel === '/') {
    return
  }

  const apiUrl = `${serverUrl}${apiPath}/channels${channel}`;
  try {
    console.log(`Making PUT request to ${apiUrl}`);
    const response = await axios.put(apiUrl, {}, { httpsAgent: agent, httpAgent: agent });
    if (response.status === 304) {
      console.log(`PUT request to ${apiUrl} returned 304 Not Modified`);
    } else {
      console.log(`PUT request to ${apiUrl} was successful`);
    }
  } catch (error) {
    if (error.response && error.response.status === 304) {
      console.log(`PUT request to ${apiUrl} returned 304 Not Modified`);
    } else {
      console.error(`Error making PUT request to ${apiUrl}:`, error);
      process.exit(1);
    }
  }
}

createChannelIfNotExists().then(() => {
  console.log(`Connecting to ${serverUrl}${channel}`);

  const socket = io(`${serverUrl}${channel}`, {
    path: socketIoEndpoint,
    agent: agent
  });

  socket.on('connect', () => {
    console.log('Connected to the server');
  });

  socket.onAny((event, data) => {
    console.log(`Received message of type: ${event}: `, data);
  });

  socket.on('disconnect', () => {
    console.log('Disconnected from the server');
  });

  if (duration > 0) {
    setTimeout(() => {
      console.log(`Stopping listening after ${duration} seconds`);
      socket.disconnect();
      process.exit(0);
    }, duration * 1000);
  }

  // Keep the script running
  process.stdin.resume();
  console.log('Press Ctrl+C to exit.');
});