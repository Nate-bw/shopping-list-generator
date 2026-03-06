import os
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
import pickle

from datetime import datetime

# --- Google API setup ---
SCOPES = ['https://www.googleapis.com/auth/tasks']


class tlManager():
    def __init__(self, key_loc='client_secret.json'):
        creds = None
        if os.path.exists('token.pkl'):
            with open('token.pkl', 'rb') as token:
                creds = pickle.load(token)

        if not creds or not creds.valid:
            flow = InstalledAppFlow.from_client_secrets_file(key_loc, SCOPES)
            creds = flow.run_local_server(port=0)
            with open('token.pkl', 'wb') as token:
                pickle.dump(creds, token)

        self.service = build('tasks', 'v1', credentials=creds)
        self.tasklist = self.TaskList(self.service, self.find_list_by_name)

    def get_service(self):
        return self.service

    class TaskList():
        def __init__(self, handler, find_list):
            self.service = handler
            self.find_list_by_name = find_list
            self.tasklist_id = None
            self.tasklist_name = None

        def open_tasklist(self, tasklist_name=None, tasklist_id=None):
            if tasklist_id is not None:
                self.tasklist_id = tasklist_id
                self.tasklist_name = self.service.tasklists().get(tasklist=self.tasklist_id).execute()["title"]
                return

            elif tasklist_name is not None:
                self.tasklist_id = self.find_list_by_name(tasklist_name)[0]["id"]
                self.tasklist_name = self.service.tasklists().get(tasklist=self.tasklist_id).execute()["title"]
                return

            elif tasklist_id is None and tasklist_name is None:
                assert False, "tasklist name or id required"

        def view_tasks(self):
            tasks = self.service.tasks().list(tasklist=self.tasklist_id).execute().get('items', [])
            return tasks

        def add_tasks(self, items: list):
            # Now add some items
            for item in items:
                task_body = {'title': item}
                self.service.tasks().insert(tasklist=self.tasklist_id, body=task_body).execute()

        def add_task(self, item: str):
            task_body = {'title': item}
            self.service.tasks().insert(tasklist=self.tasklist_id, body=task_body).execute()

        def empty_tasks(self):
            tasks = self.service.tasks().list(tasklist=self.tasklist_id).execute().get('items', [])
            for task in tasks:
                self.service.tasks().delete(tasklist=self.tasklist_id, task=task['id']).execute()

    def create_tasklist(self, title, details=False):
        tasklist_body = {'title': title}
        tasklist = self.service.tasklists().insert(body=tasklist_body).execute()
        tasklist_id = tasklist['id']
        if details is True:
            return tasklist
        else:
            return tasklist_id

    def delete_tasklist(self, tasklist_id):
        self.service.tasklists().delete(tasklist=tasklist_id).execute()

    def view_tasklists(self):
        result = self.service.tasklists().list().execute().get("items", [])
        return result

    def find_list_by_name(self, list_name="Shopping List"):
        # This returns a list of taks with the list_name in them, this is very naive
        task_lists = self.view_tasklists()
        matches = []
        for task in task_lists:
            if list_name.lower() in task["title"].lower():  # TODO(ME): add reg_edit to search better
                matches.append(task)
        if len(matches) == 0:
            matches = None
        return matches

    def empty_tasklist_by_name(self, list_name):
        list_id = self.find_list_by_name(list_name)[0]["id"]
        self.empty_tasklist(list_id)




















