"""
Django management command to import test data from CSV files located in
static/data/. This command is designed to facilitate the ingestion of test
data into the Django application. It reads CSV files corresponding to various
models defined in the DATA_MAPPING dictionary, cleans the data, and performs
bulk insertions into the database. The command also handles migrations,
logging, and provides real-time feedback on the import process.
Usage:
    python manage.py import_csv
Ensure that the CSV files are placed in the static/data/ directory and that the
DATA_MAPPING dictionary is correctly configured to map model names to their
corresponding CSV files.
"""

import os
import logging
from pprint import pformat

import pandas as pd
from django.core.management.base import BaseCommand
from django.core.management import call_command
from django.db import DatabaseError
from django.apps import apps
from django.conf import settings

from rich.console import Console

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

logger = logging.getLogger(__name__)
console = Console()


def get_cleaned_data(file_path: str) -> list[dict]:
    '''
    Clean and convert CSV data into a list of dictionaries.
    Read the file, drop duplicates, handle empty rows, and
    rename foreign key columns to match Django's conventions.
    '''
    full_file_path: str = os.path.join(settings.BASE_DIR,
                                       'static',
                                       'data',
                                       file_path)
    data: list[dict] = list()
    try:
        fk_columns = ['author', 'category', 'genre', 'title', 'review']
        df: pd.DataFrame = (
            pd
            .read_csv(full_file_path, sep=',', encoding='utf-8')
            .drop_duplicates()
            .dropna(how='all')
            .rename(columns=lambda column: f'{column}_id'
                    if column in fk_columns else column)
        )
        df = df.where(pd.notnull(df), None)
        data = df.to_dict(orient='records')
    except pd.errors.EmptyDataError:
        logger.warning(f'File {full_file_path} is empty. Skipping.')
    except Exception as e:
        logger.error(f'Error reading file {full_file_path}: {e}')
    return data


def save_by_model(model_name: str, data_mapping: dict = DATA_MAPPING):
    '''
    Perform bulk data insertion for a specific Django model.
    Resolve the model dynamically, execute a bulk insert query,
    filter conflicts, and trigger real-time log outputs.
    '''
    model_mapping: dict = data_mapping[model_name]
    model_cleaned_data: list[dict] = get_cleaned_data(model_mapping['src'])
    try:
        my_dynamic_model = apps.get_model(model_mapping['model'])
        count_before: int = my_dynamic_model.objects.count()

        instances: list = [my_dynamic_model(**row)
                           for row in model_cleaned_data]
        my_dynamic_model.objects.bulk_create(instances, ignore_conflicts=True)

        current_count: int = my_dynamic_model.objects.count()
        inserted: int = current_count - count_before
        skipped: int = len(instances) - inserted
        model_title: str = my_dynamic_model.__name__

        logger.info(
            f'Model: {model_title} | Existing: {count_before} | '
            f'Created: {inserted} | Skipped: {skipped} | '
            f'Total: {current_count}'
        )

        status_color = 'green' if inserted > 0 else 'yellow'
        console.print(
            f'[{status_color}]●[/{status_color}] '
            f'Model [bold magenta]{model_title:<10}[/bold magenta] → '
            f'[green]Created: {inserted:<3}[/green] | '
            f'[orange3]Skipped: {skipped:<3}[/orange3] | '
            f'[cyan]Total: {current_count:<3}[/cyan]'
        )

    except LookupError:
        all_available_models = sorted([model.__name__.lower()
                                       for model
                                       in apps.get_models()])
        error_msg = (
            f"Model with name '{model_name}' was not found. "
            f"Available project models: {', '.join(all_available_models)}"
        )
        logger.error(error_msg)
        raise ValueError(error_msg)
    except DatabaseError as error:
        logger.error(f'Database error during {model_name} saving: {error}')
        raise
    except ValueError:
        logger.error(f'Cleaned data dump for {model_name}: \n'
                     f'{pformat(model_cleaned_data)}')
        raise
    except Exception as error:
        logger.error(f'Unexpected error: {error}')
        raise


class Command(BaseCommand):
    '''
    Django management command to handle high-speed CSV ingestion.
    Apply pending migrations, set up tracking pipelines, and
    loop through the defined orchestration map steps.
    '''
    help = 'Command to import test data from CSV files located in static/data/'

    def handle(self, *args, **kwargs):
        log_file_path = os.path.join(settings.BASE_DIR, 'data_import.log')

        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s [%(levelname)s] %(message)s',
            handlers=[
                logging.FileHandler(log_file_path, encoding='utf-8'),
            ],
            force=True
        )

        console.print(
            '\n[bold cyan]Initializing database '
            'and migrations...[/bold cyan]'
        )
        try:
            call_command('makemigrations', verbosity=0)
            call_command('migrate', verbosity=0)
            console.print(
                '[bold green]✔ Migrations successfully '
                'applied.[/bold green]\n'
            )
        except Exception as migrate_error:
            logger.error(f'Migration application failed: {migrate_error}')
            raise migrate_error

        for model_name in DATA_MAPPING:
            save_by_model(model_name, DATA_MAPPING)

        console.print(
            '\n[bold green]✔ All files have been '
            'successfully processed![/bold green]\n'
        )
