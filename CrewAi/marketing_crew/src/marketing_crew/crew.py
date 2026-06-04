"""
MarketingCrew
-------------
CrewAI'ın en güncel YAML tabanlı mimarisini (`@CrewBase`, `@agent`, `@task`,
`@crew` dekoratörleri) kullanarak ajanları, görevleri ve crew'u tanımlar.

agents.yaml ve tasks.yaml dosyalarındaki anahtarlar bu sınıftaki metod
isimleriyle birebir eşleşmek zorundadır.
"""

from __future__ import annotations

from crewai import Agent, Crew, Process, Task
from crewai.project import CrewBase, agent, crew, task

from marketing_crew.tools import publish_instagram_post


@CrewBase
class MarketingCrew:
    """Otonom Pazarlama Ekibi."""

    # YAML dosyalarının paket içindeki göreli yolları
    agents_config = "config/agents.yaml"
    tasks_config = "config/tasks.yaml"

    # ----------------------- AGENTS -----------------------

    @agent
    def market_analyst(self) -> Agent:
        return Agent(
            config=self.agents_config["market_analyst"],
        )

    @agent
    def social_media_copywriter(self) -> Agent:
        return Agent(
            config=self.agents_config["social_media_copywriter"],
        )

    @agent
    def marketing_strategist(self) -> Agent:
        # Yayın sorumlusu Instagram Tool'una erişebilen tek ajandır.
        return Agent(
            config=self.agents_config["marketing_strategist"],
            tools=[publish_instagram_post],
        )

    # ----------------------- TASKS ------------------------

    @task
    def competitor_analysis_task(self) -> Task:
        return Task(
            config=self.tasks_config["competitor_analysis_task"],
        )

    @task
    def instagram_post_creation_task(self) -> Task:
        # human_input: true tasks.yaml'da set edildi -> bu görev bitince
        # CrewAI terminalden onay isteyecek.
        return Task(
            config=self.tasks_config["instagram_post_creation_task"],
        )

    @task
    def instagram_publish_task(self) -> Task:
        return Task(
            config=self.tasks_config["instagram_publish_task"],
        )

    # ----------------------- CREW -------------------------

    @crew
    def crew(self) -> Crew:
        return Crew(
            agents=self.agents,        # @agent ile işaretli metodlardan toplanır
            tasks=self.tasks,          # @task ile işaretli metodlardan toplanır
            process=Process.sequential,
            verbose=True,
        )
