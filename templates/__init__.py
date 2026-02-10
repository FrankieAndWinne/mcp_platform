"""Pre-built API templates for popular services"""

from backend.models.mcp import MCPDefinition, Tool, ToolParameter, AuthConfig, AuthType, Resource
import uuid


def get_all_templates():
    """Get all available templates"""
    return {
        "github": get_github_template(),
        "slack": get_slack_template(),
        "openweather": get_openweather_template(),
    }


def get_github_template() -> MCPDefinition:
    """GitHub API template"""
    return MCPDefinition(
        id=str(uuid.uuid4()),
        name="GitHub API",
        description="Access GitHub repositories, issues, and pull requests",
        version="1.0.0",
        base_url="https://api.github.com",
        authentication=AuthConfig(
            type=AuthType.BEARER,
            config={"header_name": "Authorization"}
        ),
        tools=[
            Tool(
                name="list_repositories",
                description="List repositories for the authenticated user",
                endpoint="/user/repos",
                method="GET",
                parameters=[
                    ToolParameter(
                        name="sort",
                        type="string",
                        required=False,
                        description="Sort order (created, updated, pushed, full_name)"
                    ),
                    ToolParameter(
                        name="per_page",
                        type="number",
                        required=False,
                        description="Results per page (max 100)"
                    )
                ]
            ),
            Tool(
                name="create_issue",
                description="Create a new issue in a repository",
                endpoint="/repos/{owner}/{repo}/issues",
                method="POST",
                parameters=[
                    ToolParameter(
                        name="owner",
                        type="string",
                        required=True,
                        description="Repository owner"
                    ),
                    ToolParameter(
                        name="repo",
                        type="string",
                        required=True,
                        description="Repository name"
                    ),
                    ToolParameter(
                        name="title",
                        type="string",
                        required=True,
                        description="Issue title"
                    ),
                    ToolParameter(
                        name="body",
                        type="string",
                        required=False,
                        description="Issue description"
                    )
                ]
            ),
            Tool(
                name="list_pull_requests",
                description="List pull requests in a repository",
                endpoint="/repos/{owner}/{repo}/pulls",
                method="GET",
                parameters=[
                    ToolParameter(
                        name="owner",
                        type="string",
                        required=True,
                        description="Repository owner"
                    ),
                    ToolParameter(
                        name="repo",
                        type="string",
                        required=True,
                        description="Repository name"
                    ),
                    ToolParameter(
                        name="state",
                        type="string",
                        required=False,
                        description="State: open, closed, all"
                    )
                ]
            )
        ],
        resources=[]
    )


def get_slack_template() -> MCPDefinition:
    """Slack API template"""
    return MCPDefinition(
        id=str(uuid.uuid4()),
        name="Slack API",
        description="Send messages and manage Slack channels",
        version="1.0.0",
        base_url="https://slack.com/api",
        authentication=AuthConfig(
            type=AuthType.BEARER,
            config={"header_name": "Authorization"}
        ),
        tools=[
            Tool(
                name="post_message",
                description="Post a message to a Slack channel",
                endpoint="/chat.postMessage",
                method="POST",
                parameters=[
                    ToolParameter(
                        name="channel",
                        type="string",
                        required=True,
                        description="Channel ID or name"
                    ),
                    ToolParameter(
                        name="text",
                        type="string",
                        required=True,
                        description="Message text"
                    )
                ]
            ),
            Tool(
                name="list_channels",
                description="List all channels in workspace",
                endpoint="/conversations.list",
                method="GET",
                parameters=[
                    ToolParameter(
                        name="types",
                        type="string",
                        required=False,
                        description="Channel types (public_channel, private_channel)"
                    )
                ]
            )
        ],
        resources=[]
    )


def get_openweather_template() -> MCPDefinition:
    """OpenWeather API template"""
    return MCPDefinition(
        id=str(uuid.uuid4()),
        name="OpenWeather API",
        description="Get weather data and forecasts",
        version="1.0.0",
        base_url="https://api.openweathermap.org/data/2.5",
        authentication=AuthConfig(
            type=AuthType.API_KEY,
            config={"header_name": "appid", "in": "query"}
        ),
        tools=[
            Tool(
                name="get_current_weather",
                description="Get current weather for a location",
                endpoint="/weather",
                method="GET",
                parameters=[
                    ToolParameter(
                        name="q",
                        type="string",
                        required=True,
                        description="City name, state code, and country code (e.g., 'London,UK')"
                    ),
                    ToolParameter(
                        name="units",
                        type="string",
                        required=False,
                        description="Units: metric, imperial, standard"
                    )
                ]
            ),
            Tool(
                name="get_forecast",
                description="Get 5-day weather forecast",
                endpoint="/forecast",
                method="GET",
                parameters=[
                    ToolParameter(
                        name="q",
                        type="string",
                        required=True,
                        description="City name, state code, and country code"
                    ),
                    ToolParameter(
                        name="units",
                        type="string",
                        required=False,
                        description="Units: metric, imperial, standard"
                    )
                ]
            )
        ],
        resources=[]
    )
