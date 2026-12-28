from src.domain.ports import AIInsightsContext, AIInsightsResult
from src.domain.value_objects import AIProviderType


class MockAIInsightsGateway:
    """Deterministic offline AI insights generator for Demo mode and tests."""

    def generate_insights(
        self,
        context: AIInsightsContext,
        *,
        api_key: str | None = None,
    ) -> AIInsightsResult:
        _ = api_key  # Mock provider ignores any BYOK key and never stores it.
        eng_rate = (context.engagement / context.followers * 100) if context.followers > 0 else 0.0
        sorted_posts = sorted(
            context.posts,
            key=lambda p: p.total_interactions,
            reverse=True,
        )
        top_post = sorted_posts[0] if sorted_posts else None
        worst_post = sorted_posts[-1] if len(sorted_posts) > 1 else None

        summary = (
            f"{context.page_name} registra {context.followers:,} seguidores, "
            f"{context.reach:,} de alcance y {context.engagement:,} interacciones en 28 días "
            f"(tasa agregada de {eng_rate:.1f}% sobre seguidores)."
        )

        findings: list[str] = [
            (
                f"Se detectaron {len(context.alerts)} alerta(s) activa(s) "
                f"y {context.new_posts_count} publicaciones recientes en la ventana de 28 días."
            )
        ]
        if top_post is not None:
            preview = (top_post.message or "Publicación sin texto")[:60]
            findings.append(
                f"Mayor rendimiento: '{preview}' con {top_post.total_interactions} interacciones."
            )
        if worst_post is not None:
            preview = (worst_post.message or "Publicación sin texto")[:60]
            findings.append(
                f"Menor rendimiento: '{preview}' con {worst_post.total_interactions} interacciones."
            )

        recommendations = [
            (
                "Replica el formato educativo o detrás de cámaras de tu publicación con "
                "mayor interacción al menos 2 veces por semana."
            ),
            (
                "Mantén una cadencia mínima de 4 a 5 publicaciones semanales para sostener "
                "el alcance orgánico en la ventana móvil de 28 días."
            ),
            (
                "Reescribe avisos operativos con una llamada a la acción clara o pregunta "
                "abierta para elevar comentarios y compartidos."
            ),
        ]

        return AIInsightsResult(
            provider=AIProviderType.MOCK,
            executive_summary=summary,
            key_findings=findings,
            recommendations=recommendations,
        )
