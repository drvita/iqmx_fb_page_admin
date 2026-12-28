from datetime import UTC, datetime, timedelta

from src.domain.ports import FetchedPageData, FetchedPostData, SocialUserProfile
from src.domain.value_objects import SocialPlatform


class DemoSocialGateway:
    """Offline demo gateway returning realistic PulseBoard AI sample pages."""

    def verify_user_token(self, access_token: str) -> SocialUserProfile | None:
        if not access_token:
            return None
        return SocialUserProfile(
            external_id="demo-evaluator-001",
            name="Evaluador Demo",
            email="demo@pulseboard.ai",
            access_token="demo-token",
        )

    def exchange_long_lived_token(self, short_lived_token: str) -> str:
        return short_lived_token

    def fetch_pages_and_posts(
        self,
        access_token: str | None = None,
        *,
        days: int = 28,
    ) -> list[FetchedPageData]:
        now = datetime.now(UTC)
        return [
            FetchedPageData(
                platform=SocialPlatform.FACEBOOK,
                external_page_id="demo_pulse_coffee",
                name="Pulse Coffee Roasters",
                category="Cafetería de Especialidad",
                access_token=None,
                followers=14280,
                reach=68450,
                engagement=4120,
                posts=[
                    FetchedPostData(
                        external_post_id="demo_coffee_01",
                        message=(
                            "Nuevo microlote de Huila con notas a cacao y frutos rojos. "
                            "Disponible en barra y suscripción mensual."
                        ),
                        created_time=now - timedelta(days=1),
                        is_published=True,
                        full_picture=None,
                        reactions_count=214,
                        comments_count=38,
                        shares_count=27,
                    ),
                    FetchedPostData(
                        external_post_id="demo_coffee_02",
                        message=(
                            "Guía rápida: 3 errores comunes al preparar V60 en casa "
                            "y cómo ajustar la molienda en segundos."
                        ),
                        created_time=now - timedelta(days=4),
                        is_published=True,
                        full_picture=None,
                        reactions_count=342,
                        comments_count=64,
                        shares_count=89,
                    ),
                    FetchedPostData(
                        external_post_id="demo_coffee_03",
                        message=(
                            "Este sábado abrimos cata abierta con nuestro maestro tostador. "
                            "Cupos limitados en sede central."
                        ),
                        created_time=now - timedelta(days=9),
                        is_published=True,
                        full_picture=None,
                        reactions_count=96,
                        comments_count=19,
                        shares_count=11,
                    ),
                    FetchedPostData(
                        external_post_id="demo_coffee_04",
                        message="Horario extendido viernes y sábado hasta las 21:00.",
                        created_time=now - timedelta(days=14),
                        is_published=True,
                        full_picture=None,
                        reactions_count=58,
                        comments_count=4,
                        shares_count=2,
                    ),
                    FetchedPostData(
                        external_post_id="demo_coffee_05",
                        message=(
                            "Detrás de cámaras: cómo calibramos nuestro perfil de tueste "
                            "para espresso balanceado."
                        ),
                        created_time=now - timedelta(days=20),
                        is_published=True,
                        full_picture=None,
                        reactions_count=275,
                        comments_count=41,
                        shares_count=52,
                    ),
                ],
            ),
            FetchedPageData(
                platform=SocialPlatform.FACEBOOK,
                external_page_id="demo_aura_fitness",
                name="Aura Fitness Studio",
                category="Centro de Entrenamiento",
                access_token=None,
                followers=9640,
                reach=39120,
                engagement=1890,
                posts=[
                    FetchedPostData(
                        external_post_id="demo_aura_01",
                        message=(
                            "Reto de 21 días de movilidad y fuerza funcional. "
                            "Comienza el próximo lunes con seguimiento personalizado."
                        ),
                        created_time=now - timedelta(days=2),
                        is_published=True,
                        full_picture=None,
                        reactions_count=154,
                        comments_count=29,
                        shares_count=34,
                    ),
                    FetchedPostData(
                        external_post_id="demo_aura_02",
                        message=(
                            "Recordatorio: actualiza tu reserva con 4 horas de anticipación "
                            "para liberar cupos en clases pico."
                        ),
                        created_time=now - timedelta(days=6),
                        is_published=True,
                        full_picture=None,
                        reactions_count=28,
                        comments_count=3,
                        shares_count=1,
                    ),
                    FetchedPostData(
                        external_post_id="demo_aura_03",
                        message=(
                            "Rutina express de 15 minutos para descargar tensión cervical "
                            "después de jornadas frente al monitor."
                        ),
                        created_time=now - timedelta(days=12),
                        is_published=True,
                        full_picture=None,
                        reactions_count=219,
                        comments_count=47,
                        shares_count=68,
                    ),
                    FetchedPostData(
                        external_post_id="demo_aura_04",
                        message="Conoce los nuevos turnos matutinos de Pilates Reformer.",
                        created_time=now - timedelta(days=18),
                        is_published=True,
                        full_picture=None,
                        reactions_count=62,
                        comments_count=11,
                        shares_count=7,
                    ),
                ],
            ),
        ]
