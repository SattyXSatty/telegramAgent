#!/bin/bash

# Kill process on a specific port
# Usage: ./kill_port.sh 8000

if [ -z "$1" ]; then
    echo "Usage: ./kill_port.sh <port>"
    echo "Example: ./kill_port.sh 8000"
    exit 1
fi

PORT=$1

echo "🔍 Checking port $PORT..."

# Find process using the port
PID=$(lsof -ti :$PORT)

if [ -z "$PID" ]; then
    echo "✅ Port $PORT is free"
    exit 0
fi

echo "⚠️  Port $PORT is in use by process $PID"

# Get process details
PROCESS=$(ps -p $PID -o comm= 2>/dev/null)
echo "   Process: $PROCESS"

# Ask for confirmation
read -p "Kill process $PID? (y/n) " -n 1 -r
echo

if [[ $REPLY =~ ^[Yy]$ ]]; then
    kill -9 $PID
    echo "✅ Process $PID killed"
    echo "✅ Port $PORT is now free"
else
    echo "❌ Cancelled"
    exit 1
fi
