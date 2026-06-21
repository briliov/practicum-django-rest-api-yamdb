import os
import logging
from pprint import pformat

import pandas as pd
from django.core.management.base import BaseCommand
from django.core.management import call_command
from django.db import DatabaseError
from django.apps import apps
from django.conf import settings

DATA_MAPPING = {
    'users': {
        'model': 'users.User',
        'src': 'users.csv',
    },
    'category': {
        'model': 'titles.Category',
        'src': 'category.csv',
    },
    'genre': {
        'model': 'titles.Genre',
        'src': 'genre.csv',
    },
    'titles': {
        'model': 'titles.Title',
        'src': 'titles.csv',
    },
    'review': {
        'model': 'reviews.Review',
        'src': 'review.csv',
    },
    'comments': {
        'model': 'reviews.Comment',
        'src': 'comments.csv',
    },
}


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger(__name__)


def get_cleaned_data(file_path: str) -> list[dict]:
    """
    Возвращает проверенные, очищенные данные в виде словаря.
    """
    full_file_path: str = os.path.join(settings.BASE_DIR,
                                       'static',
                                       'data',
                                       file_path)
    data: list[dict] = list()
    try:
        df: pd.DataFrame = (
            pd
            .read_csv(full_file_path, sep=',', encoding='utf-8')
            .drop_duplicates()
            .dropna(how='any')
            .rename(columns=lambda column: f'{column}_id'
                    if column in ['author'] + list(DATA_MAPPING.keys())
                    else column)
        )
        data: list[dict] = df.to_dict(orient='records')
    except pd.errors.EmptyDataError:
        logger.warning(f"Файл {full_file_path} пуст. Пропускаем.")
    except Exception as e:
        logger.error(f"Ошибка при чтении файла {full_file_path}: {e}")
    return data


def save_by_model(model_name: str, data_mapping: dict = DATA_MAPPING):
    """
    Находит модель Django по её имени и массово сохраняет переданные данные.
    """
    model_mapping: dict = data_mapping[model_name]
    model_cleaned_data: list[dict] = get_cleaned_data(model_mapping['src'])
    try:
        MyDynamicModel = apps.get_model(model_mapping['model'])
        instances: list = [MyDynamicModel(**row) for row in model_cleaned_data]
        logger.info(f'Успешно импортировано {len(instances)} '
                    f'записей в модель {MyDynamicModel.__name__}')
    except IndexError:
        all_available_models = sorted([model.__name__.lower()
                                       for model in apps.get_models()])
        error_msg = (
            f"Модель с именем '{model_name}' не найдена. "
            f"Доступные модели в проекте: {', '.join(all_available_models)}"
        )
        logger.error(error_msg)
        raise ValueError(error_msg)
    except DatabaseError as error:
        logger.error(f'Ошибка базы данных при сохранении модели {model_name}: '
                     f'{error}')
        raise error
    except ValueError as error:
        logger.error(f'Очищенные данные для {model_name}: \n'
                     f'{pformat(model_cleaned_data)}')
        raise error


class Command(BaseCommand):
    """
    Кастомная management-команда Django для массового импорта.
    Вызывается в консоли через команду: python manage.py import_csv
    """
    help = 'Command to import test data from CSV files located in static/data/'

    def handle(self, *args, **kwargs):
        logger.info("Запуск подготовки базы данных и выполнения миграций...")
        try:
            call_command('makemigrations')
            call_command('migrate')
            logger.info("Миграции успешно проверены и применены.")
        except Exception as migrate_error:
            logger.error(f"Не удалось применить миграции: {migrate_error}")
            raise migrate_error
        for model_name in DATA_MAPPING:
            save_by_model(model_name, DATA_MAPPING)
