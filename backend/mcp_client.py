import json
from typing import Dict, Any, List
from mcp_server import MCPServer

class MCPClient:
    """
    An MCP-compliant client that connects to the MCPServer.
    Communicates via standard JSON-RPC 2.0 protocols.
    """
    def __init__(self):
        self.server = MCPServer()

    def discover_tools(self) -> List[Dict[str, Any]]:
        """
        Discovers tools hosted by the MCP server using a JSON-RPC listing envelope.
        """
        # Formulate listing request
        request = {
            "jsonrpc": "2.0",
            "method": "tools/list",
            "id": 1
        }
        
        # In a real socket/SSE transport, this would go over the wire.
        # We model the protocol boundary by converting request and executing locally.
        request_str = json.dumps(request)
        parsed_req = json.loads(request_str)
        
        if parsed_req.get("method") == "tools/list":
            tools = self.server.list_tools()
            response = {
                "jsonrpc": "2.0",
                "result": {"tools": tools},
                "id": parsed_req.get("id")
            }
            return response["result"]["tools"]
        
        return []

    def execute_tool(self, tool_name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        """
        Executes a tool on the MCP server using a JSON-RPC calling envelope.
        """
        request = {
            "jsonrpc": "2.0",
            "method": "tools/call",
            "params": {
                "name": tool_name,
                "arguments": arguments
            },
            "id": 1
        }
        
        # Serialize/Deserialize to ensure strict protocol boundary enforcement
        request_str = json.dumps(request)
        parsed_req = json.loads(request_str)
        
        params = parsed_req.get("params", {})
        target_tool = params.get("name")
        args = params.get("arguments", {})
        
        # Call the server's call tool router
        result = self.server.call_tool(target_tool, args)
        
        # Package and return as a JSON-RPC response
        response = {
            "jsonrpc": "2.0",
            "result": result,
            "id": parsed_req.get("id")
        }
        
        return response["result"]
