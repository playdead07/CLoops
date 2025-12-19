"""
Minimal Python wrapper for cloops.microservices SDK pattern.
This provides the same interface as the C# SDK for Python compatibility.
"""

import asyncio
import json
import nats
from typing import Callable, Dict, Any, Optional


class Microservice:
    """
    Python implementation of cloops.microservices.Microservice
    Provides the same interface as the C# SDK.
    """
    
    def __init__(self, name: Optional[str] = None):
        self.name = name or "microservice"
        self.handlers: Dict[str, Callable] = {}
        self.nc = None
    
    def handler(self, subject: str):
        """
        Decorator to register a handler for a NATS subject.
        
        Usage:
            @service.handler("ip.geolocation")
            async def handle_ip(msg):
                return {"result": "ok"}
        """
        def decorator(func: Callable):
            self.handlers[subject] = func
            return func
        return decorator
    
    async def _message_handler(self, subject: str, handler: Callable):
        """Internal message handler wrapper."""
        async def wrapper(msg):
            try:
                # Parse message data
                if msg.data:
                    try:
                        data = json.loads(msg.data.decode('utf-8'))
                    except json.JSONDecodeError:
                        # Handle malformed JSON (e.g., {ip:8.8.8.8})
                        data_str = msg.data.decode('utf-8').strip()
                        import re
                        match = re.match(r'\{(\w+):([^}]+)\}', data_str)
                        if match:
                            key, value = match.groups()
                            data = {key: value.strip('"\'')}
                        else:
                            data = {}
                else:
                    data = {}
                
                # Call the handler
                result = await handler(data)
                
                # Send reply if reply subject exists
                if msg.reply and result is not None:
                    response_json = json.dumps(result).encode()
                    await self.nc.publish(msg.reply, response_json)
            except Exception as e:
                error_response = {"error": str(e)}
                if msg.reply:
                    error_json = json.dumps(error_response).encode()
                    await self.nc.publish(msg.reply, error_json)
        
        return wrapper
    
    async def start(self):
        """Start the microservice and connect to NATS."""
        # Connect to NATS server
        self.nc = await nats.connect()
        
        print(f"Connected to NATS server")
        print(f"Service: {self.name}")
        
        # Subscribe to all registered subjects
        for subject, handler in self.handlers.items():
            message_handler = await self._message_handler(subject, handler)
            await self.nc.subscribe(subject, cb=message_handler)
            print(f"Subscribed to: {subject}")
        
        # Keep running
        try:
            while True:
                await asyncio.sleep(1)
        except KeyboardInterrupt:
            print("\nShutting down...")
        finally:
            if self.nc:
                await self.nc.close()

