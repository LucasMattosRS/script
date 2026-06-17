from apscheduler.schedulers.blocking import BlockingScheduler

from config.settings import Settings

from services.process_service import envio_processos
from services.process_service import retorno_processos
from services.cn52n_service import processar_cn52n


def iniciar_scheduler():

    scheduler = BlockingScheduler()

    # HORARIOS VEM DO Settings (.env), nao hardcoded
    scheduler.add_job(
        envio_processos,
        'cron',
        hour=Settings.ENVIO_HORA,
        minute=Settings.ENVIO_MINUTO
    )

    scheduler.add_job(
        retorno_processos,
        'cron',
        hour=Settings.RETORNO_HORA,
        minute=Settings.RETORNO_MINUTO
    )

    scheduler.add_job(
        processar_cn52n,
        'cron',
        hour=Settings.CN52N_HORA,
        minute=Settings.CN52N_MINUTO
    )

    scheduler.start()
