#!/usr/bin/env python3

###########################################################################
#
#  Copyright 2024 Google LLC
#
#  Licensed under the Apache License, Version 2.0 (the "License");
#  you may not use this file except in compliance with the License.
#  You may obtain a copy of the License at
#
#      https://www.apache.org/licenses/LICENSE-2.0
#
#  Unless required by applicable law or agreed to in writing, software
#  distributed under the License is distributed on an "AS IS" BASIS,
#  WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
#  See the License for the specific language governing permissions and
#  limitations under the License.
#
###########################################################################

"""BigQuery helper service for ABCD assessments."""

from google.cloud import bigquery
from google.api_core.exceptions import Conflict
from typing import List


class BigQueryService:
    def __init__(self, project_id: str, credentials=None):
        self.project_id = project_id
        self.credentials = credentials
        self.client = bigquery.Client(project=project_id, credentials=credentials)

    def create_dataset(self, dataset_name: str, location: str = "US") -> bool:
        dataset_id = f"{self.project_id}.{dataset_name}"
        dataset = bigquery.Dataset(dataset_id)
        dataset.location = location

        try:
            self.client.create_dataset(dataset, exists_ok=True)
            return True
        except Exception as e:
            print(f"Error creating dataset: {e}")
            return False

    def create_table(self, dataset_name: str, table_name: str, schema: List[bigquery.SchemaField]) -> bool:
        table_id = f"{self.project_id}.{dataset_name}.{table_name}"
        table = bigquery.Table(table_id, schema=schema)

        try:
            self.client.create_table(table)
            return True
        except Conflict:
            # Table already exists
            return True
        except Exception as e:
            print(f"Error creating table: {e}")
            return False

    def load_table_from_dataframe(
        self,
        dataset_name: str,
        table_name: str,
        dataframe,
        schema: List[bigquery.SchemaField],
        write_disposition: str = "WRITE_APPEND"
    ) -> None:
        table_id = f"{self.project_id}.{dataset_name}.{table_name}"

        job_config = bigquery.LoadJobConfig(
            schema=schema,
            write_disposition=write_disposition,
        )

        job = self.client.load_table_from_dataframe(
            dataframe, table_id, job_config=job_config
        )
        job.result()  # Wait for job to complete
        print(f"Loaded {job.output_rows} rows into {table_id}.")
