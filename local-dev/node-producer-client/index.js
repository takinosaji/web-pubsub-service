const io = require('socket.io-client');
const axios = require('axios');
const https = require('https');
const http = require('http');
const { v4: uuidv4 } = require('uuid');

const serverUrl = process.argv[2] || 'http://localhost:3000';
const channel = process.argv[3] || '/';
const messageRate = parseInt(process.argv[4], 10) || 1; // messages per second
const duration = parseInt(process.argv[5], 10) || 0; // duration in seconds
const apiPath = process.argv[6] || '/api';
const socketIoEndpoint = process.argv[7] || '/socket.io';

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
  console.log(`Connecting to ${serverUrl}${channel} with endpoint ${socketIoEndpoint}`);

  const socket = io(`${serverUrl}${channel}`, {
    path: socketIoEndpoint,
    agent: agent
  });

  socket.on('connect', () => {
    console.log('Connected to the server');

    const interval = 1000 / messageRate;
    let sentMessages = 0;

    const messageInterval = setInterval(() => {
      if (duration !== 0 && sentMessages >= messageRate * duration) {
        clearInterval(messageInterval);
        console.log('Finished sending messages');
        process.exit(1);
      }

      if (socket.connected) {
        const message = { id: sentMessages, timestamp: new Date().toISOString(), workflowId__: uuidv4() };
        socket.emit('message', message);
        console.log(`Sent message: ${JSON.stringify(message)}`);
        sentMessages++;
      } else {
        clearInterval(messageInterval);
        console.log('Stopped sending messages due to disconnection');
      }
    }, interval);
  });

  socket.on('disconnect', () => {
    console.log('Disconnected from the server');
  });
});