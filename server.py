from mcp.server.fastmcp import FastMCP

mcp = FastMCP("factory")

@mcp.tool()
def get_machine_status(machine: str) -> str:
    """Возвращает текущее состояние станка по его номеру."""
    machines = {"3": "стоит, перегрев", "5": "работает, сильная вибрация"}
    return machines.get(machine, "станок не найден")

@mcp.tool()
def get_downtime(machine: str, days: int) -> str:
    """Возвращает простой станка в минутах за последние дни."""
    return "40"

mcp.run()