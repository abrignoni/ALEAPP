import re

from scripts.artifacts.Deepseek_ChatInfo import read_databases
from scripts.ilapfuncs import artifact_processor

__artifacts_v2__ = {
    "deepseek_user_info": {
        "name": "Deepseek User Info",
        "description": "Stored Deepseek account fields id, token, email and mobile_number from app_user_info",
        "author": "RicardoBentoSantos, @AlexisBrignoni, Codex, Claude",
        "creation_date": "2026-05-24",
        "last_update_date": "2026-12-22",
        "requirements": "none",
        "category": "AI Assistants",
        "notes": "Mobile Number retains mobile_number as stored, including empty, whitespace and zero values. SQL NULL "
                 "renders blank; stored text Not Found is retained. The stored field does not establish phone validity "
                 "or account availability. When an extraction holds the same database under more than one storage path and "
                 "the copies differ, each is read and a row they share is reported once. A copy in a rollback folder is read "
                 "as a file of its own. Android User is taken from the folder the database sits in (data/data is user 0) and is "
                 "blank when that names no user.",
        "paths": ('*/com.deepseek.chat/databases/deepseek_chat.db*',),
        "output_types": ["html", "lava", "tsv"],
        "artifact_icon": "user"
    }
}

_ACCOUNT_DATABASE = re.compile(r'^deepseek_chat\.db$')


def _accounts(db, _name, _user):
    return db.execute('SELECT id, token, email, mobile_number FROM app_user_info')


@artifact_processor
def deepseek_user_info(context):
    data_headers = ('User ID', 'Token', 'Email', 'Mobile Number', 'Android User')
    data_list, source_path = read_databases(context, _ACCOUNT_DATABASE, _accounts)
    return data_headers, data_list, source_path
