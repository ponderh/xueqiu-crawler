"""命令行界面"""
import typer
from rich.console import Console
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TimeRemainingColumn
from rich.panel import Panel
from rich import box
import asyncio
from pathlib import Path
from typing import Optional

from ..core.crawler import CrawlerEngine
from ..config import load_config, get_config
from ..storage import StorageFactory

app = typer.Typer(help="雪球网数据爬虫")
console = Console()


@app.command()
def crawl(
    target_stock: str = typer.Option("SH688598", "--stock", "-s", help="目标股票代码"),
    max_depth: int = typer.Option(3, "--depth", "-d", help="爬取深度 (1-3)"),
    output_format: str = typer.Option("csv", "--format", "-f", help="输出格式 (csv, json)"),
    config_file: Optional[Path] = typer.Option(None, "--config", "-c", help="配置文件路径"),
    quiet: bool = typer.Option(False, "--quiet", "-q", help="安静模式，不显示进度"),
):
    """开始爬取雪球数据"""
    
    # 加载配置
    config = load_config(str(config_file) if config_file else None)
    
    # 更新配置
    config.update({
        "filters": {
            "target_stock": target_stock,
        },
        "crawler": {
            "max_depth": max_depth,
        }
    })
    
    # 显示配置信息
    if not quiet:
        console.print(Panel.fit(
            f"[bold cyan]雪球爬虫启动[/bold cyan]\n"
            f"目标股票: [green]{target_stock}[/green]\n"
            f"爬取深度: [green]{max_depth}[/green]\n"
            f"输出格式: [green]{output_format}[/green]",
            title="配置信息",
            border_style="blue"
        ))
    
    # 创建爬取引擎
    crawler = CrawlerEngine(config)
    
    # 运行爬取
    if quiet:
        posts = crawler.run()
    else:
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            BarColumn(),
            TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
            TimeRemainingColumn(),
            console=console,
        ) as progress:
            task = progress.add_task("正在爬取数据...", total=100)
            
            # 模拟进度更新
            for i in range(10):
                progress.update(task, advance=10, description=f"爬取进度 ({i+1}/10)")
                asyncio.sleep(0.1)  # 模拟工作
            
            posts = crawler.run()
            progress.update(task, completed=100, description="爬取完成！")
    
    # 显示结果
    if not quiet:
        show_results(posts, config)


@app.command()
def stats(
    config_file: Optional[Path] = typer.Option(None, "--config", "-c", help="配置文件路径"),
):
    """显示统计数据"""
    
    config = load_config(str(config_file) if config_file else None)
    
    # 创建存储后端
    backend_type = config.get("storage.backend", "csv")
    storage = StorageFactory.create_backend(
        backend_type,
        csv_path=config.get("storage.csv_path", "data/posts.csv")
    )
    
    # 获取统计信息
    stats_data = storage.get_stats()
    
    # 显示统计表格
    table = Table(title="数据统计", box=box.ROUNDED)
    table.add_column("指标", style="cyan", no_wrap=True)
    table.add_column("数值", style="green")
    
    for key, value in stats_data.items():
        if isinstance(value, (int, float)):
            table.add_row(key.replace("_", " ").title(), str(value))
        else:
            table.add_row(key.replace("_", " ").title(), value)
    
    console.print(table)


@app.command()
def config_show(
    config_file: Optional[Path] = typer.Option(None, "--config", "-c", help="配置文件路径"),
):
    """显示当前配置"""
    
    config = load_config(str(config_file) if config_file else None)
    
    table = Table(title="当前配置", box=box.ROUNDED)
    table.add_column("配置项", style="cyan", no_wrap=True)
    table.add_column("值", style="green")
    
    # 显示主要配置
    config_dict = config.config
    
    def add_config_rows(prefix: str, data: dict):
        for key, value in data.items():
            full_key = f"{prefix}.{key}" if prefix else key
            if isinstance(value, dict):
                add_config_rows(full_key, value)
            else:
                table.add_row(full_key, str(value))
    
    add_config_rows("", config_dict)
    
    console.print(table)


def show_results(posts: list, config):
    """显示爬取结果"""
    
    if not posts:
        console.print("[yellow]没有爬取到数据[/yellow]")
        return
    
    # 结果统计
    table = Table(title="爬取结果统计", box=box.ROUNDED)
    table.add_column("统计项", style="cyan")
    table.add_column("数量", style="green")
    
    table.add_row("总帖子数", str(len(posts)))
    table.add_row("去重后", str(len(set(p.link for p in posts))))
    
    # 作者统计
    authors = set(p.author for p in posts)
    table.add_row("作者数", str(len(authors)))
    
    # 回复和点赞统计
    total_replies = sum(p.reply_count for p in posts)
    total_likes = sum(p.like_count for p in posts)
    table.add_row("总回复数", str(total_replies))
    table.add_row("总点赞数", str(total_likes))
    
    console.print(table)
    
    # 显示前5条帖子
    console.print("\n[bold cyan]最新帖子:[/bold cyan]")
    sample_table = Table(box=box.SIMPLE)
    sample_table.add_column("标题", style="magenta", no_wrap=True)
    sample_table.add_column("作者", style="yellow")
    sample_table.add_column("时间", style="blue")
    sample_table.add_column("回复/点赞", style="green")
    
    for post in posts[:5]:
        sample_table.add_row(
            post.title[:30] + "..." if len(post.title) > 30 else post.title,
            post.author,
            post.publish_time.strftime("%Y-%m-%d"),
            f"{post.reply_count}/{post.like_count}"
        )
    
    console.print(sample_table)
    
    # 文件保存信息
    csv_path = config.get("storage.csv_path", "data/posts.csv")
    console.print(f"\n[green]✓ 数据已保存到: {csv_path}[/green]")


if __name__ == "__main__":
    app()