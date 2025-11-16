import requests
import os
import asyncio
import aiohttp
from loguru import logger
from typing import Optional, Dict, Any, List
import datetime

# AXLE_TOKEN должен быть установлен через переменные окружения
AXLE_TOKEN = os.getenv("AXLE_TOKEN")
if not AXLE_TOKEN:
    raise ValueError("AXLE_TOKEN не установлен в переменных окружения")

# ID сотрудника по умолчанию для создания клиентов
DEFAULT_CSA_ID = 1  # ID сотрудника по умолчанию для создания клиентов

# Базовый URL API
API_BASE_URL = "https://api.axle-crm.com/v1"    

class AxleCRMClient:
    """
    Клиент для работы с API AxleCRM
    """
    def __init__(self, api_key: str = None):
        self.api_key = api_key or AXLE_TOKEN
        self.headers = {
            "Api-key": self.api_key,  # Ключ с маленькой буквы 'k' как в работающем curl-запросе
            "Accept": "application/json",
            "Content-Type": "application/json"
        }
        self._session = None
    
    async def _get_session(self) -> aiohttp.ClientSession:
        """
        Получает или создает aiohttp сессию
        """
        if self._session is None or self._session.closed:
            self._session = aiohttp.ClientSession()
        return self._session
    
    async def close(self):
        """
        Закрывает сессию
        """
        if self._session and not self._session.closed:
            await self._session.close()
    
    async def get_client(self, client_id: int) -> Optional[Dict[str, Any]]:
        """
        Получение клиента по его ID
        """
        try:
            client_url = f"{API_BASE_URL}/client/{client_id}"
            session = await self._get_session()
            
            async with session.get(client_url, headers=self.headers) as response:
                response.raise_for_status()
                return await response.json()
                
        except Exception as e:
            logger.error(f"Ошибка получения клиента из AxleCRM: {str(e)}")
            return None
    
    async def create_client(self, 
                          first_name: str,
                          last_name: str = None,
                          middle_name: str = None,
                          dob: str = None,
                          sex: str = None,
                          phone: str = None,
                          email: str = None,
                          card_number: str = None,
                          bonus_balance: int = None,
                          comment: str = None,
                          csa_id: int = None,
                          loyalty_id = None,
                          cohort_id = None,
                          subscription_sms: bool = False) -> Optional[Dict[str, Any]]:
        """
        Создание нового клиента в AxleCRM
        Обязательные поля по документации API:
        - first_name: имя клиента
        - phone: телефон клиента
        """
        try:
            client_url = f"{API_BASE_URL}/client/add"
            # Базовые данные клиента - обязательные поля
            client_data = {
                "first_name": first_name,
                "last_name": last_name or "",
                "middle_name": middle_name or "",
                "dob": dob,
                "sex": sex or "male",
                "phone": phone,  # теперь только реальный номер
                "subscription_sms": False,
                "email": email or "none@axle-crm.com",
                "card_number": comment,
                "bonus_balance": None,
                "comment": comment,
                "loyalty_id": None,
                "cohort_id": None
            }
            
            # Добавляем необязательные поля, если они указаны
            if last_name:
                client_data["last_name"] = last_name
                
            if middle_name:
                client_data["middle_name"] = middle_name
                
            if dob:
                client_data["dob"] = dob
                
            if sex and sex in ["male", "female"]:
                client_data["sex"] = sex
                
            if email:
                client_data["email"] = email
                
            if card_number:
                client_data["card_number"] = card_number
                
            if comment:
                client_data["comment"] = comment
                
            if subscription_sms is not None:
                client_data["subscription_sms"] = subscription_sms
                
            if csa_id:
                client_data["csa_id"] = csa_id

            # Вывод полного запроса для отладки
            headers_debug = {**self.headers}
            if "Api-key" in headers_debug:
                headers_debug["Api-key"] = f"{headers_debug['Api-key'][:4]}...{headers_debug['Api-key'][-4:]}"
            logger.debug(f"URL: {client_url}")
            logger.debug(f"Заголовки: {headers_debug}")
            logger.info(f"Отправка данных в AxleCRM: {client_data}")
            
            # Отправляем запрос на создание клиента
            session = await self._get_session()
            
            async with session.post(client_url, json=client_data, headers=self.headers) as response:
                status = response.status
                logger.info(f"Получен ответ от AxleCRM API: статус {status}")
                
                # Пытаемся получить JSON, даже если статус не 200
                try:
                    result_text = await response.text()
                    logger.info(f"Текст ответа: {result_text}")
                    
                    if result_text:
                        try:
                            result = await response.json()
                            logger.info(f"JSON ответ: {result}")
                        except Exception as json_error:
                            logger.error(f"Ошибка парсинга JSON: {str(json_error)}")
                            result = {"status": "error", "text_response": result_text}
                    else:
                        result = {"status": "empty_response"}
                except Exception as text_error:
                    logger.error(f"Ошибка получения текста ответа: {str(text_error)}")
                    result = {"status": "error_reading_response"}
                
                # Проверяем статус
                response.raise_for_status()
                
            logger.info(f"Клиент успешно создан в AxleCRM: {first_name}")
            
            return result
            
        except aiohttp.ClientResponseError as e:
            logger.error(f"Ошибка HTTP при создании клиента в AxleCRM: {e.status} - {e.message}")
            return None
        except Exception as e:
            logger.error(f"Неизвестная ошибка создания клиента в AxleCRM: {str(e)}")
            logger.exception(e)  # Логируем полный стек-трейс для отладки
            return None
    
    async def update_client(self, 
                          client_id: int,
                          first_name: str = None,
                          last_name: str = None,
                          middle_name: str = None,
                          dob: str = None,
                          sex: str = None,
                          phone: str = None,
                          email: str = None,
                          card_number: str = None,
                          comment: str = None,
                          subscription_sms: bool = None,
                          loyalty_id: Any = None,
                          cohort_id: Any = None,
                          bonus_balance: int | None = None) -> Optional[Dict[str, Any]]:
        """
        Обновление данных существующего клиента
        """
        try:
            client_url = f"{API_BASE_URL}/client/update"
            
            # Базовые данные для обновления
            # Собираем payload строго по документации, включая null-поля
            normalized_phone = None
            if phone is not None:
                normalized_phone = ''.join(ch for ch in phone if ch.isdigit())
                if normalized_phone.startswith('8'):
                    normalized_phone = '7' + normalized_phone[1:]
                if normalized_phone.startswith('00'):
                    normalized_phone = normalized_phone[2:]

            update_data = {
                "client_id": client_id,
                "first_name": first_name if first_name is not None else None,
                "last_name": last_name if last_name is not None else None,
                "middle_name": middle_name if middle_name is not None else None,
                "dob": dob if dob is not None else None,
                "sex": sex if sex in ["male", "female"] else None,
                "phone": normalized_phone if normalized_phone is not None else None,
                "subscription_sms": True if subscription_sms is None else subscription_sms,
                "email": email if email is not None else None,
                "card_number": card_number if card_number is not None else None,
                # Axle успешно принял строковый bonus_balance в ручном тесте
                "bonus_balance": (str(bonus_balance) if bonus_balance is not None else None),
                "comment": comment if comment is not None else None,
                "loyalty_id": loyalty_id if loyalty_id is not None else None,
                "cohort_id": cohort_id if cohort_id is not None else None,
            }

            # Логи запроса
            try:
                headers_debug = {**self.headers}
                if "Api-key" in headers_debug:
                    headers_debug["Api-key"] = f"{headers_debug['Api-key'][:4]}...{headers_debug['Api-key'][-4:]}"
                logger.info(f"Axle UPDATE payload: {update_data}")
                logger.debug(f"Axle UPDATE headers: {headers_debug}")
            except Exception:
                pass

            # Отправляем запрос на обновление клиента
            session = await self._get_session()
            
            async with session.post(client_url, json=update_data, headers=self.headers) as response:
                status = response.status
                text = await response.text()
                logger.info(f"Axle UPDATE status={status}, text={text}")
                response.raise_for_status()
                try:
                    result = await response.json()
                except Exception:
                    result = {"status": status, "text": text}
                
            logger.info(f"Данные клиента успешно обновлены в AxleCRM: ID {client_id}")
            
            return result
            
        except Exception as e:
            logger.error(f"Ошибка обновления данных клиента в AxleCRM: {str(e)}")
            return None

    async def update_client_minimal(self,
                                    *,
                                    client_id: int,
                                    first_name: str,
                                    last_name: str,
                                    middle_name: str | None,
                                    dob: str | None,
                                    sex: str | None,
                                    phone: str,
                                    subscription_sms: bool,
                                    email: str | None,
                                    card_number: str | None,
                                    bonus_balance: int | str) -> Optional[Dict[str, Any]]:
        """
        Минимальный апдейт строго как в рабочем axle_test.py
        (без loyalty_id, cohort_id, comment и прочего).
        """
        try:
            client_url = f"{API_BASE_URL}/client/update"
            session = await self._get_session()
            # Нормализуем телефон под формат из рабочего примера (только цифры, без '+')
            normalized_phone = ''.join(ch for ch in (phone or '') if ch.isdigit()) or None
            if normalized_phone and normalized_phone.startswith('8'):
                normalized_phone = '7' + normalized_phone[1:]

            payload = {
                "client_id": client_id,
                "first_name": first_name,
                "last_name": last_name,
                "middle_name": middle_name,
                "dob": dob,
                "sex": sex,
                "phone": normalized_phone,
                "subscription_sms": subscription_sms,
                "email": email or "none@axle-crm.com",
                "card_number": card_number,
                "bonus_balance": str(bonus_balance),
            }

            headers_debug = {**self.headers}
            if "Api-key" in headers_debug:
                headers_debug["Api-key"] = f"{headers_debug['Api-key'][:4]}...{headers_debug['Api-key'][-4:]}"
            logger.info(f"Axle UPDATE (minimal) payload: {payload}")
            logger.debug(f"Axle UPDATE headers: {headers_debug}")

            async with session.post(client_url, json=payload, headers=self.headers) as response:
                status = response.status
                text = await response.text()
                logger.info(f"Axle UPDATE (minimal) status={status}, text={text}")
                response.raise_for_status()
                try:
                    result = await response.json()
                except Exception:
                    result = {"status": status, "text": text}
            return result
        except Exception as e:
            logger.error(f"Ошибка минимального обновления клиента в AxleCRM: {str(e)}")
            return None

    async def accrue_bonus_minimal(self, *, client_id: int, amount: int,
                                   first_name: str, last_name: str,
                                   middle_name: str | None, dob: str | None, sex: str | None,
                                   phone: str, email: str | None, card_number: str | None,
                                   subscription_sms: bool = True) -> Optional[int]:
        current = await self.get_bonus_balance(client_id)
        if current is None:
            return None
        new_balance = max(0, current + amount)
        ok = await self.update_client_minimal(client_id=client_id, first_name=first_name, last_name=last_name,
                                              middle_name=middle_name, dob=dob, sex=sex, phone=phone,
                                              subscription_sms=subscription_sms, email=email,
                                              card_number=card_number, bonus_balance=new_balance)
        return new_balance if ok is not None else None

    async def redeem_bonus_minimal(self, *, client_id: int, amount: int,
                                   first_name: str, last_name: str,
                                   middle_name: str | None, dob: str | None, sex: str | None,
                                   phone: str, email: str | None, card_number: str | None,
                                   subscription_sms: bool = True) -> Optional[int]:
        current = await self.get_bonus_balance(client_id)
        if current is None:
            return None
        new_balance = max(0, current - amount)
        ok = await self.update_client_minimal(client_id=client_id, first_name=first_name, last_name=last_name,
                                              middle_name=middle_name, dob=dob, sex=sex, phone=phone,
                                              subscription_sms=subscription_sms, email=email,
                                              card_number=card_number, bonus_balance=new_balance)
        return new_balance if ok is not None else None

    async def set_bonus_balance(self, client_id: int, new_balance: int) -> Optional[Dict[str, Any]]:
        """
        Устанавливает новый бонусный баланс клиента.
        """
        try:
            return await self.update_client(client_id=client_id, bonus_balance=new_balance)
        except Exception as e:
            logger.error(f"Ошибка установки бонусного баланса в AxleCRM: {str(e)}")
            return None

    async def change_bonus(self, client_id: int, delta: int, *, first_name: str | None = None, last_name: str | None = None, middle_name: str | None = None, dob: str | None = None, sex: str | None = None, phone: str | None = None, subscription_sms: bool | None = None, email: str | None = None, card_number: str | None = None, comment: str | None = None, loyalty_id: Any = None, cohort_id: Any = None) -> Optional[int]:
        """
        Меняет бонусный баланс на delta (может быть отрицательным). Возвращает новый баланс.
        """
        try:
            current = await self.get_bonus_balance(client_id)
            if current is None:
                return None
            new_balance = current + delta
            if new_balance < 0:
                new_balance = 0
            # Некоторые окружения Axle требуют передачу базовых полей вместе с bonus_balance
            # Используем минимальный апдейт как в axle_test.py
            result = await self.update_client_minimal(
                client_id=client_id,
                first_name=first_name or "",
                last_name=last_name or "",
                middle_name=middle_name,
                dob=dob,
                sex=sex,
                phone=phone or "",
                subscription_sms=True if subscription_sms is None else subscription_sms,
                email=email,
                card_number=card_number,
                bonus_balance=new_balance,
            )
            if result is None:
                return None
            return new_balance
        except Exception as e:
            logger.error(f"Ошибка изменения бонусного баланса: {str(e)}")
            return None
    
    async def delete_client(self, client_id: int) -> bool:
        """
        Удаление клиента по его ID
        """
        try:
            client_url = f"{API_BASE_URL}/client/delete"
            session = await self._get_session()
            
            async with session.post(client_url, json={"client_id": client_id}, headers=self.headers) as response:
                response.raise_for_status()
                
            logger.info(f"Клиент с ID {client_id} успешно удален в AxleCRM")
            return True
            
        except Exception as e:
            logger.error(f"Ошибка при удалении клиента из AxleCRM: {str(e)}")
            return False
    
    
    async def get_bonus_balance(self, client_id: int) -> Optional[int]:
        """
        Получение бонусного баланса клиента по его ID
        """
        try:
            client_url = f"{API_BASE_URL}/client/{client_id}"
            session = await self._get_session()
            
            async with session.get(client_url, headers=self.headers) as response:
                response.raise_for_status()
                client_data = await response.json()
                
                # Извлекаем bonus_balance из ответа
                bonus_balance = client_data.get("bonus_balance", 0)
                logger.info(f"Получен бонусный баланс для клиента {client_id}: {bonus_balance}")
                return bonus_balance
                
        except Exception as e:
            logger.error(f"Ошибка получения бонусного баланса из AxleCRM: {str(e)}")
            return None

# Создаем клиент при импорте модуля
axle_client = AxleCRMClient()

# Обработчик для завершения работы приложения
async def close_axle_client():
    await axle_client.close()

# Асинхронная функция для регистрации пользователя в AxleCRM
async def register_user_in_axle(telegram_id: int, name: str, last_name: str = None, birth_date: str = None, phone: str = None) -> Dict[str, Any]:
    """
    Регистрирует пользователя в AxleCRM.
    Возвращает данные созданного клиента или заглушку в случае ошибки.
    Args:
        telegram_id: Идентификатор пользователя в Telegram
        name: Имя пользователя 
        last_name: Фамилия пользователя 
        birth_date: Дата рождения в формате строки ISO 
        phone: Телефон пользователя 
    """
    try:
        # Удаляем дефолт: if not phone: phone = DEFAULT_PHONE
        logger.info(f"Регистрация в AxleCRM: telegram_id={telegram_id}, name={name}, phone={phone}")
        # Проверяем соединение
        logger.info(f"API URL: {API_BASE_URL}")
        logger.info(f"API Key (замаскирован): {axle_client.api_key[:4]}...{axle_client.api_key[-4:] if len(axle_client.api_key) > 8 else '****'}")
        # Добавляем комментарий с Telegram ID для упрощения интеграции
        comment = f"Telegram ID: {telegram_id}"
        # Создаем нового клиента с обязательными полями и всеми доступными данными
        client_data = await axle_client.create_client(
            first_name=name,
            last_name=last_name,
            middle_name="",
            dob=birth_date,
            sex=None,
            phone=phone,
            subscription_sms=False,
            email=None,
            card_number=comment,
            bonus_balance=None,
            comment=comment,
            loyalty_id=None,
            cohort_id=None, 
        )
        
        if client_data:
            # Ищем ID клиента в ответе
            client_id = client_data.get("id") or client_data.get("client_id")
            if client_id:
                logger.info(f"Клиент успешно зарегистрирован в AxleCRM: {name} (Telegram ID: {telegram_id}, AxleCRM ID: {client_id})")
                # Добавляем информацию об успехе
                client_data["success"] = True
                return client_data
            else:
                logger.warning(f"Клиент создан, но ID не получен: {name} (Telegram ID: {telegram_id})")
                return {
                    "status": "partial_success",
                    "message": "Клиент создан, но не получен ID",
                    "raw_response": client_data,
                    "success": True
                }
        else:
            logger.error(f"Ошибка регистрации клиента в AxleCRM (нет данных в ответе)")
            # Возвращаем заглушку вместо None
            return {
                "status": "error",
                "message": "Ошибка регистрации в AxleCRM",
                "success": False,
                "axle_id": None
            }
            
    except Exception as e:
        logger.error(f"Ошибка при регистрации пользователя в AxleCRM: {str(e)}")
        logger.exception(e)  # Логируем полный стек-трейс для отладки
        
        # Возвращаем заглушку вместо None
        return {
            "status": "error",
            "message": f"Внутренняя ошибка: {str(e)}",
            "success": False,
            "axle_id": None
        }