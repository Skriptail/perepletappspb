from datetime import datetime
import pytz

from app.dao.models import QRActionLog
from app.dao.session_maker_fast_api import db

MOSCOW_TZ = pytz.timezone("Europe/Moscow")


from loguru import logger

async def log_qr_action(session, employee_tg_id, guest_tg_id, action, coupon=None):
    try:
        logger.info(f"Создаем запись в QRActionLog: employee={employee_tg_id}, guest={guest_tg_id}, action={action}")
        log = QRActionLog(
            employee_tg_id=employee_tg_id,  # TG ID сотрудника
            guest_tg_id=guest_tg_id,
            action=action,
            coupon=coupon
        )
        logger.info(f"Объект QRActionLog создан, добавляем в сессию")
        session.add(log)
        logger.info(f"Объект добавлен в сессию успешно")
    except Exception as e:
        logger.error(f"Ошибка в log_qr_action: {e}")
        raise

def log_bonus_balance_change(session, guest_tg_id, old_balance, new_balance):
    """
    Логирует изменение бонусного баланса пользователя
    """
    try:
        if old_balance != new_balance:
            action = f"изменение бонусного баланса: {old_balance} -> {new_balance}"
            logger.info(f"Логируем изменение бонусного баланса для пользователя {guest_tg_id}: {action}")
            
            log = QRActionLog(
                employee_tg_id=None,  # Системное изменение, не от сотрудника
                guest_tg_id=guest_tg_id,
                action=action,
                coupon=None
            )
            session.add(log)
            logger.info(f"Запись об изменении бонусного баланса добавлена в сессию")
    except Exception as e:
        logger.error(f"Ошибка при логировании изменения бонусного баланса: {e}")
        # Не прерываем выполнение, только логируем ошибку
