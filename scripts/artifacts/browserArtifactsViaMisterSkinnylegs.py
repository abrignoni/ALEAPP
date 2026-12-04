__artifacts_v2__ = {
    'binance_user_details_msl_plugin': {
        'name': 'Browser Data - Binance User Details (Mister Skinnylegs)',
        'description': 'Recovers Binance User Details records from the Chromium cache folder this module locates for the profile; when it cannot locate one, no cache records are read',
        'author': 'Mister Skinnylegs Contributors',
        'creation_date': '2026-07-16',
        'last_update_date': '2026-12-04',
        'requirements': 'mister_skinnylegs @ git+https://github.com/cclgroupltd/mister-skinnylegs.git@v0.0.18',
        'category': 'MSL Web Artifacts',
        'notes': 'The named mister-skinnylegs plugin is run once for each matched folder named Default that holds a Web Data file; a Chromium profile under any other folder name is not read. Where a description names the cache, that is the cache folder this module locates from the profile path: cache/Cache/Cache_Data or cache/Cache under the package folder for a profile below app_chrome, and cache/WebView/Default/HTTP Cache/Cache_Data or cache/WebView/Default/HTTP Cache for a profile below a webview or xwalk folder. For any other profile location no cache folder is searched for. When no cache folder is located the plugin is run without one, and what each plugin returns in that case was not established here. A profile for which the plugin raises a database or value error is logged and skipped. A warning the Chromium reader issues through the logging module while the plugin runs, such as a cache file it could not open or damaged data in a LevelDB file that it skipped, is written to the log with the plugin name and profile path. The reader does not log everything it skips, so no warning does not establish that a profile was read in full. No rows does not establish that the site was not used.',
        'paths': '*/Default/Web Data',
        'output_types': ['html', 'lava', 'tsv'],
        'artifact_icon': 'globe',
    },
    'binance_balances_msl_plugin': {
        'name': 'Browser Data - Binance Balances (Mister Skinnylegs)',
        'description': 'Recovers Binance Balance records from the Cache',
        'author': 'Mister Skinnylegs Contributors',
        'creation_date': '2026-07-16',
        'last_update_date': '2026-12-04',
        'requirements': 'mister_skinnylegs @ git+https://github.com/cclgroupltd/mister-skinnylegs.git@v0.0.18',
        'category': 'MSL Web Artifacts',
        'notes': 'The named mister-skinnylegs plugin is run once for each matched folder named Default that holds a Web Data file; a Chromium profile under any other folder name is not read. Where a description names the cache, that is the cache folder this module locates from the profile path: cache/Cache/Cache_Data or cache/Cache under the package folder for a profile below app_chrome, and cache/WebView/Default/HTTP Cache/Cache_Data or cache/WebView/Default/HTTP Cache for a profile below a webview or xwalk folder. For any other profile location no cache folder is searched for. When no cache folder is located the plugin is run without one, and what each plugin returns in that case was not established here. A profile for which the plugin raises a database or value error is logged and skipped. A warning the Chromium reader issues through the logging module while the plugin runs, such as a cache file it could not open or damaged data in a LevelDB file that it skipped, is written to the log with the plugin name and profile path. The reader does not log everything it skips, so no warning does not establish that a profile was read in full. No rows does not establish that the site was not used.',
        'paths': '*/Default/Web Data',
        'output_types': ['html', 'lava', 'tsv'],
        'artifact_icon': 'globe',
    },
    'bing_searches_msl_plugin': {
        'name': 'Browser Data - Bing searches (Mister Skinnylegs)',
        'description': 'Recovers Bing searches from URLs in history, cache',
        'author': 'Mister Skinnylegs Contributors',
        'creation_date': '2026-07-16',
        'last_update_date': '2026-12-04',
        'requirements': 'mister_skinnylegs @ git+https://github.com/cclgroupltd/mister-skinnylegs.git@v0.0.18',
        'category': 'MSL Web Artifacts',
        'notes': 'The named mister-skinnylegs plugin is run once for each matched folder named Default that holds a Web Data file; a Chromium profile under any other folder name is not read. Where a description names the cache, that is the cache folder this module locates from the profile path: cache/Cache/Cache_Data or cache/Cache under the package folder for a profile below app_chrome, and cache/WebView/Default/HTTP Cache/Cache_Data or cache/WebView/Default/HTTP Cache for a profile below a webview or xwalk folder. For any other profile location no cache folder is searched for. When no cache folder is located the plugin is run without one, and what each plugin returns in that case was not established here. A profile for which the plugin raises a database or value error is logged and skipped. A warning the Chromium reader issues through the logging module while the plugin runs, such as a cache file it could not open or damaged data in a LevelDB file that it skipped, is written to the log with the plugin name and profile path. The reader does not log everything it skips, so no warning does not establish that a profile was read in full. No rows does not establish that the site was not used.',
        'paths': '*/Default/Web Data',
        'output_types': ['html', 'lava', 'tsv'],
        'artifact_icon': 'globe',
    },
    'chatgpt_chat_information_msl_plugin': {
        'name': 'Browser Data - ChatGPT Chat Information (Mister Skinnylegs)',
        'description': 'Recovers ChatGPT chat information from History and Cache',
        'author': 'Mister Skinnylegs Contributors',
        'creation_date': '2026-07-16',
        'last_update_date': '2026-12-04',
        'requirements': 'mister_skinnylegs @ git+https://github.com/cclgroupltd/mister-skinnylegs.git@v0.0.18',
        'category': 'MSL Web Artifacts',
        'notes': 'The named mister-skinnylegs plugin is run once for each matched folder named Default that holds a Web Data file; a Chromium profile under any other folder name is not read. Where a description names the cache, that is the cache folder this module locates from the profile path: cache/Cache/Cache_Data or cache/Cache under the package folder for a profile below app_chrome, and cache/WebView/Default/HTTP Cache/Cache_Data or cache/WebView/Default/HTTP Cache for a profile below a webview or xwalk folder. For any other profile location no cache folder is searched for. When no cache folder is located the plugin is run without one, and what each plugin returns in that case was not established here. A profile for which the plugin raises a database or value error is logged and skipped. A warning the Chromium reader issues through the logging module while the plugin runs, such as a cache file it could not open or damaged data in a LevelDB file that it skipped, is written to the log with the plugin name and profile path. The reader does not log everything it skips, so no warning does not establish that a profile was read in full. No rows does not establish that the site was not used.',
        'paths': '*/Default/Web Data',
        'output_types': ['html', 'lava', 'tsv'],
        'artifact_icon': 'globe',
    },
    'chatgpt_user_information_msl_plugin': {
        'name': 'Browser Data - ChatGPT User Information (Mister Skinnylegs)',
        'description': 'Recovers ChatGPT user information from Cache',
        'author': 'Mister Skinnylegs Contributors',
        'creation_date': '2026-07-16',
        'last_update_date': '2026-12-04',
        'requirements': 'mister_skinnylegs @ git+https://github.com/cclgroupltd/mister-skinnylegs.git@v0.0.18',
        'category': 'MSL Web Artifacts',
        'notes': 'The named mister-skinnylegs plugin is run once for each matched folder named Default that holds a Web Data file; a Chromium profile under any other folder name is not read. Where a description names the cache, that is the cache folder this module locates from the profile path: cache/Cache/Cache_Data or cache/Cache under the package folder for a profile below app_chrome, and cache/WebView/Default/HTTP Cache/Cache_Data or cache/WebView/Default/HTTP Cache for a profile below a webview or xwalk folder. For any other profile location no cache folder is searched for. When no cache folder is located the plugin is run without one, and what each plugin returns in that case was not established here. A profile for which the plugin raises a database or value error is logged and skipped. A warning the Chromium reader issues through the logging module while the plugin runs, such as a cache file it could not open or damaged data in a LevelDB file that it skipped, is written to the log with the plugin name and profile path. The reader does not log everything it skips, so no warning does not establish that a profile was read in full. No rows does not establish that the site was not used.',
        'paths': '*/Default/Web Data',
        'output_types': ['html', 'lava', 'tsv'],
        'artifact_icon': 'globe',
    },
    'coinbase_payment_methods_msl_plugin': {
        'name': 'Browser Data - Coinbase Payment Methods (Mister Skinnylegs)',
        'description': 'Recovers Coinbase Payment Methods records from the Cache',
        'author': 'Mister Skinnylegs Contributors',
        'creation_date': '2026-07-16',
        'last_update_date': '2026-12-04',
        'requirements': 'mister_skinnylegs @ git+https://github.com/cclgroupltd/mister-skinnylegs.git@v0.0.18',
        'category': 'MSL Web Artifacts',
        'notes': 'The named mister-skinnylegs plugin is run once for each matched folder named Default that holds a Web Data file; a Chromium profile under any other folder name is not read. Where a description names the cache, that is the cache folder this module locates from the profile path: cache/Cache/Cache_Data or cache/Cache under the package folder for a profile below app_chrome, and cache/WebView/Default/HTTP Cache/Cache_Data or cache/WebView/Default/HTTP Cache for a profile below a webview or xwalk folder. For any other profile location no cache folder is searched for. When no cache folder is located the plugin is run without one, and what each plugin returns in that case was not established here. A profile for which the plugin raises a database or value error is logged and skipped. A warning the Chromium reader issues through the logging module while the plugin runs, such as a cache file it could not open or damaged data in a LevelDB file that it skipped, is written to the log with the plugin name and profile path. The reader does not log everything it skips, so no warning does not establish that a profile was read in full. No rows does not establish that the site was not used.',
        'paths': '*/Default/Web Data',
        'output_types': ['html', 'lava', 'tsv'],
        'artifact_icon': 'globe',
    },
    'coinbase_user_details_msl_plugin': {
        'name': 'Browser Data - Coinbase User Details (Mister Skinnylegs)',
        'description': 'Recovers Coinbase User Details records from the Cache',
        'author': 'Mister Skinnylegs Contributors',
        'creation_date': '2026-07-16',
        'last_update_date': '2026-12-04',
        'requirements': 'mister_skinnylegs @ git+https://github.com/cclgroupltd/mister-skinnylegs.git@v0.0.18',
        'category': 'MSL Web Artifacts',
        'notes': 'The named mister-skinnylegs plugin is run once for each matched folder named Default that holds a Web Data file; a Chromium profile under any other folder name is not read. Where a description names the cache, that is the cache folder this module locates from the profile path: cache/Cache/Cache_Data or cache/Cache under the package folder for a profile below app_chrome, and cache/WebView/Default/HTTP Cache/Cache_Data or cache/WebView/Default/HTTP Cache for a profile below a webview or xwalk folder. For any other profile location no cache folder is searched for. When no cache folder is located the plugin is run without one, and what each plugin returns in that case was not established here. A profile for which the plugin raises a database or value error is logged and skipped. A warning the Chromium reader issues through the logging module while the plugin runs, such as a cache file it could not open or damaged data in a LevelDB file that it skipped, is written to the log with the plugin name and profile path. The reader does not log everything it skips, so no warning does not establish that a profile was read in full. No rows does not establish that the site was not used.',
        'paths': '*/Default/Web Data',
        'output_types': ['html', 'lava', 'tsv'],
        'artifact_icon': 'globe',
    },
    'coinbase_balances_msl_plugin': {
        'name': 'Browser Data - Coinbase Balances (Mister Skinnylegs)',
        'description': 'Recovers Coinbase Balances records from the Cache',
        'author': 'Mister Skinnylegs Contributors',
        'creation_date': '2026-07-16',
        'last_update_date': '2026-12-04',
        'requirements': 'mister_skinnylegs @ git+https://github.com/cclgroupltd/mister-skinnylegs.git@v0.0.18',
        'category': 'MSL Web Artifacts',
        'notes': 'The named mister-skinnylegs plugin is run once for each matched folder named Default that holds a Web Data file; a Chromium profile under any other folder name is not read. Where a description names the cache, that is the cache folder this module locates from the profile path: cache/Cache/Cache_Data or cache/Cache under the package folder for a profile below app_chrome, and cache/WebView/Default/HTTP Cache/Cache_Data or cache/WebView/Default/HTTP Cache for a profile below a webview or xwalk folder. For any other profile location no cache folder is searched for. When no cache folder is located the plugin is run without one, and what each plugin returns in that case was not established here. A profile for which the plugin raises a database or value error is logged and skipped. A warning the Chromium reader issues through the logging module while the plugin runs, such as a cache file it could not open or damaged data in a LevelDB file that it skipped, is written to the log with the plugin name and profile path. The reader does not log everything it skips, so no warning does not establish that a profile was read in full. No rows does not establish that the site was not used.',
        'paths': '*/Default/Web Data',
        'output_types': ['html', 'lava', 'tsv'],
        'artifact_icon': 'globe',
    },
    'coinbase_transactions_msl_plugin': {
        'name': 'Browser Data - Coinbase Transactions (Mister Skinnylegs)',
        'description': 'Recovers Coinbase Transactions from the Cache',
        'author': 'Mister Skinnylegs Contributors',
        'creation_date': '2026-07-16',
        'last_update_date': '2026-12-04',
        'requirements': 'mister_skinnylegs @ git+https://github.com/cclgroupltd/mister-skinnylegs.git@v0.0.18',
        'category': 'MSL Web Artifacts',
        'notes': 'The named mister-skinnylegs plugin is run once for each matched folder named Default that holds a Web Data file; a Chromium profile under any other folder name is not read. Where a description names the cache, that is the cache folder this module locates from the profile path: cache/Cache/Cache_Data or cache/Cache under the package folder for a profile below app_chrome, and cache/WebView/Default/HTTP Cache/Cache_Data or cache/WebView/Default/HTTP Cache for a profile below a webview or xwalk folder. For any other profile location no cache folder is searched for. When no cache folder is located the plugin is run without one, and what each plugin returns in that case was not established here. A profile for which the plugin raises a database or value error is logged and skipped. A warning the Chromium reader issues through the logging module while the plugin runs, such as a cache file it could not open or damaged data in a LevelDB file that it skipped, is written to the log with the plugin name and profile path. The reader does not log everything it skips, so no warning does not establish that a profile was read in full. No rows does not establish that the site was not used.',
        'paths': '*/Default/Web Data',
        'output_types': ['html', 'lava', 'tsv'],
        'artifact_icon': 'globe',
    },
    'deepseek_user_information_msl_plugin': {
        'name': 'Browser Data - DeepSeek User Information (Mister Skinnylegs)',
        'description': 'Recovers DeepSeek user information from Cache',
        'author': 'Mister Skinnylegs Contributors',
        'creation_date': '2026-07-16',
        'last_update_date': '2026-12-04',
        'requirements': 'mister_skinnylegs @ git+https://github.com/cclgroupltd/mister-skinnylegs.git@v0.0.18',
        'category': 'MSL Web Artifacts',
        'notes': 'The named mister-skinnylegs plugin is run once for each matched folder named Default that holds a Web Data file; a Chromium profile under any other folder name is not read. Where a description names the cache, that is the cache folder this module locates from the profile path: cache/Cache/Cache_Data or cache/Cache under the package folder for a profile below app_chrome, and cache/WebView/Default/HTTP Cache/Cache_Data or cache/WebView/Default/HTTP Cache for a profile below a webview or xwalk folder. For any other profile location no cache folder is searched for. When no cache folder is located the plugin is run without one, and what each plugin returns in that case was not established here. A profile for which the plugin raises a database or value error is logged and skipped. A warning the Chromium reader issues through the logging module while the plugin runs, such as a cache file it could not open or damaged data in a LevelDB file that it skipped, is written to the log with the plugin name and profile path. The reader does not log everything it skips, so no warning does not establish that a profile was read in full. No rows does not establish that the site was not used.',
        'paths': '*/Default/Web Data',
        'output_types': ['html', 'lava', 'tsv'],
        'artifact_icon': 'globe',
    },
    'deepseek_chat_session_information_msl_plugin': {
        'name': 'Browser Data - DeepSeek Chat Session Information (Mister Skinnylegs)',
        'description': 'Recovers DeepSeek Chat Session Information from Cache and History',
        'author': 'Mister Skinnylegs Contributors',
        'creation_date': '2026-07-16',
        'last_update_date': '2026-12-04',
        'requirements': 'mister_skinnylegs @ git+https://github.com/cclgroupltd/mister-skinnylegs.git@v0.0.18',
        'category': 'MSL Web Artifacts',
        'notes': 'The named mister-skinnylegs plugin is run once for each matched folder named Default that holds a Web Data file; a Chromium profile under any other folder name is not read. Where a description names the cache, that is the cache folder this module locates from the profile path: cache/Cache/Cache_Data or cache/Cache under the package folder for a profile below app_chrome, and cache/WebView/Default/HTTP Cache/Cache_Data or cache/WebView/Default/HTTP Cache for a profile below a webview or xwalk folder. For any other profile location no cache folder is searched for. When no cache folder is located the plugin is run without one, and what each plugin returns in that case was not established here. A profile for which the plugin raises a database or value error is logged and skipped. A warning the Chromium reader issues through the logging module while the plugin runs, such as a cache file it could not open or damaged data in a LevelDB file that it skipped, is written to the log with the plugin name and profile path. The reader does not log everything it skips, so no warning does not establish that a profile was read in full. No rows does not establish that the site was not used.',
        'paths': '*/Default/Web Data',
        'output_types': ['html', 'lava', 'tsv'],
        'artifact_icon': 'globe',
    },
    'deepseek_chat_messages_msl_plugin': {
        'name': 'Browser Data - DeepSeek Chat Messages (Mister Skinnylegs)',
        'description': 'Recovers DeepSeek Chat Messages from Cache',
        'author': 'Mister Skinnylegs Contributors',
        'creation_date': '2026-07-16',
        'last_update_date': '2026-12-04',
        'requirements': 'mister_skinnylegs @ git+https://github.com/cclgroupltd/mister-skinnylegs.git@v0.0.18',
        'category': 'MSL Web Artifacts',
        'notes': 'The named mister-skinnylegs plugin is run once for each matched folder named Default that holds a Web Data file; a Chromium profile under any other folder name is not read. Where a description names the cache, that is the cache folder this module locates from the profile path: cache/Cache/Cache_Data or cache/Cache under the package folder for a profile below app_chrome, and cache/WebView/Default/HTTP Cache/Cache_Data or cache/WebView/Default/HTTP Cache for a profile below a webview or xwalk folder. For any other profile location no cache folder is searched for. When no cache folder is located the plugin is run without one, and what each plugin returns in that case was not established here. A profile for which the plugin raises a database or value error is logged and skipped. A warning the Chromium reader issues through the logging module while the plugin runs, such as a cache file it could not open or damaged data in a LevelDB file that it skipped, is written to the log with the plugin name and profile path. The reader does not log everything it skips, so no warning does not establish that a profile was read in full. No rows does not establish that the site was not used.',
        'paths': '*/Default/Web Data',
        'output_types': ['html', 'lava', 'tsv'],
        'artifact_icon': 'globe',
    },
    'discord_chat_messages_msl_plugin': {
        'name': 'Browser Data - Discord Chat Messages (Mister Skinnylegs)',
        'description': 'Recovers Discord chat messages from the Cache',
        'author': 'Mister Skinnylegs Contributors',
        'creation_date': '2026-07-16',
        'last_update_date': '2026-12-04',
        'requirements': 'mister_skinnylegs @ git+https://github.com/cclgroupltd/mister-skinnylegs.git@v0.0.18',
        'category': 'MSL Web Artifacts',
        'notes': 'The named mister-skinnylegs plugin is run once for each matched folder named Default that holds a Web Data file; a Chromium profile under any other folder name is not read. Where a description names the cache, that is the cache folder this module locates from the profile path: cache/Cache/Cache_Data or cache/Cache under the package folder for a profile below app_chrome, and cache/WebView/Default/HTTP Cache/Cache_Data or cache/WebView/Default/HTTP Cache for a profile below a webview or xwalk folder. For any other profile location no cache folder is searched for. When no cache folder is located the plugin is run without one, and what each plugin returns in that case was not established here. A profile for which the plugin raises a database or value error is logged and skipped. A warning the Chromium reader issues through the logging module while the plugin runs, such as a cache file it could not open or damaged data in a LevelDB file that it skipped, is written to the log with the plugin name and profile path. The reader does not log everything it skips, so no warning does not establish that a profile was read in full. No rows does not establish that the site was not used.',
        'paths': '*/Default/Web Data',
        'output_types': ['html', 'lava', 'tsv'],
        'artifact_icon': 'globe',
    },
    'dropbox_session_storage_user_activity_msl_plugin': {
        'name': 'Browser Data - Dropbox Session Storage User Activity (Mister Skinnylegs)',
        'description': "Reports the Dropbox 'uxa' records held in Session Storage (last active time, visit id, previous URL and clicked link values as the site stored them)",
        'author': 'Mister Skinnylegs Contributors',
        'creation_date': '2026-07-16',
        'last_update_date': '2026-12-04',
        'requirements': 'mister_skinnylegs @ git+https://github.com/cclgroupltd/mister-skinnylegs.git@v0.0.18',
        'category': 'MSL Web Artifacts',
        'notes': 'The named mister-skinnylegs plugin is run once for each matched folder named Default that holds a Web Data file; a Chromium profile under any other folder name is not read. Where a description names the cache, that is the cache folder this module locates from the profile path: cache/Cache/Cache_Data or cache/Cache under the package folder for a profile below app_chrome, and cache/WebView/Default/HTTP Cache/Cache_Data or cache/WebView/Default/HTTP Cache for a profile below a webview or xwalk folder. For any other profile location no cache folder is searched for. When no cache folder is located the plugin is run without one, and what each plugin returns in that case was not established here. A profile for which the plugin raises a database or value error is logged and skipped. A warning the Chromium reader issues through the logging module while the plugin runs, such as a cache file it could not open or damaged data in a LevelDB file that it skipped, is written to the log with the plugin name and profile path. The reader does not log everything it skips, so no warning does not establish that a profile was read in full. No rows does not establish that the site was not used.',
        'paths': '*/Default/Web Data',
        'output_types': ['html', 'lava', 'tsv'],
        'artifact_icon': 'globe',
    },
    'dropbox_file_system_msl_plugin': {
        'name': 'Browser Data - Dropbox File System (Mister Skinnylegs)',
        'description': 'Recovers a partial file system from URLs in the history',
        'author': 'Mister Skinnylegs Contributors',
        'creation_date': '2026-07-16',
        'last_update_date': '2026-12-04',
        'requirements': 'mister_skinnylegs @ git+https://github.com/cclgroupltd/mister-skinnylegs.git@v0.0.18',
        'category': 'MSL Web Artifacts',
        'notes': 'The named mister-skinnylegs plugin is run once for each matched folder named Default that holds a Web Data file; a Chromium profile under any other folder name is not read. Where a description names the cache, that is the cache folder this module locates from the profile path: cache/Cache/Cache_Data or cache/Cache under the package folder for a profile below app_chrome, and cache/WebView/Default/HTTP Cache/Cache_Data or cache/WebView/Default/HTTP Cache for a profile below a webview or xwalk folder. For any other profile location no cache folder is searched for. When no cache folder is located the plugin is run without one, and what each plugin returns in that case was not established here. A profile for which the plugin raises a database or value error is logged and skipped. A warning the Chromium reader issues through the logging module while the plugin runs, such as a cache file it could not open or damaged data in a LevelDB file that it skipped, is written to the log with the plugin name and profile path. The reader does not log everything it skips, so no warning does not establish that a profile was read in full. No rows does not establish that the site was not used.',
        'paths': '*/Default/Web Data',
        'output_types': ['html', 'lava', 'tsv'],
        'artifact_icon': 'globe',
    },
    'dropbox_thumbnails_msl_plugin': {
        'name': 'Browser Data - Dropbox Thumbnails (Mister Skinnylegs)',
        'description': 'Recovers thumbnails for files stored in Dropbox',
        'author': 'Mister Skinnylegs Contributors',
        'creation_date': '2026-07-16',
        'last_update_date': '2026-12-04',
        'requirements': 'mister_skinnylegs @ git+https://github.com/cclgroupltd/mister-skinnylegs.git@v0.0.18',
        'category': 'MSL Web Artifacts',
        'notes': 'The named mister-skinnylegs plugin is run once for each matched folder named Default that holds a Web Data file; a Chromium profile under any other folder name is not read. Where a description names the cache, that is the cache folder this module locates from the profile path: cache/Cache/Cache_Data or cache/Cache under the package folder for a profile below app_chrome, and cache/WebView/Default/HTTP Cache/Cache_Data or cache/WebView/Default/HTTP Cache for a profile below a webview or xwalk folder. For any other profile location no cache folder is searched for. When no cache folder is located the plugin is run without one, and what each plugin returns in that case was not established here. A profile for which the plugin raises a database or value error is logged and skipped. A warning the Chromium reader issues through the logging module while the plugin runs, such as a cache file it could not open or damaged data in a LevelDB file that it skipped, is written to the log with the plugin name and profile path. The reader does not log everything it skips, so no warning does not establish that a profile was read in full. No rows does not establish that the site was not used.',
        'paths': '*/Default/Web Data',
        'output_types': ['html', 'lava', 'tsv'],
        'artifact_icon': 'globe',
    },
    'duckduckgo_searches_msl_plugin': {
        'name': 'Browser Data - Duckduckgo searches (Mister Skinnylegs)',
        'description': 'Recovers Duckduckgo searches from URLs in history, cache',
        'author': 'Mister Skinnylegs Contributors',
        'creation_date': '2026-07-16',
        'last_update_date': '2026-12-04',
        'requirements': 'mister_skinnylegs @ git+https://github.com/cclgroupltd/mister-skinnylegs.git@v0.0.18',
        'category': 'MSL Web Artifacts',
        'notes': 'The named mister-skinnylegs plugin is run once for each matched folder named Default that holds a Web Data file; a Chromium profile under any other folder name is not read. Where a description names the cache, that is the cache folder this module locates from the profile path: cache/Cache/Cache_Data or cache/Cache under the package folder for a profile below app_chrome, and cache/WebView/Default/HTTP Cache/Cache_Data or cache/WebView/Default/HTTP Cache for a profile below a webview or xwalk folder. For any other profile location no cache folder is searched for. When no cache folder is located the plugin is run without one, and what each plugin returns in that case was not established here. A profile for which the plugin raises a database or value error is logged and skipped. A warning the Chromium reader issues through the logging module while the plugin runs, such as a cache file it could not open or damaged data in a LevelDB file that it skipped, is written to the log with the plugin name and profile path. The reader does not log everything it skips, so no warning does not establish that a profile was read in full. No rows does not establish that the site was not used.',
        'paths': '*/Default/Web Data',
        'output_types': ['html', 'lava', 'tsv'],
        'artifact_icon': 'globe',
    },
    'google_drive_files_and_folders_msl_plugin': {
        'name': 'Browser Data - Google Drive Files and Folders (Mister Skinnylegs)',
        'description': 'Recovers Google Drive and Docs folder and file names (and urls) from history records',
        'author': 'Mister Skinnylegs Contributors',
        'creation_date': '2026-07-16',
        'last_update_date': '2026-12-04',
        'requirements': 'mister_skinnylegs @ git+https://github.com/cclgroupltd/mister-skinnylegs.git@v0.0.18',
        'category': 'MSL Web Artifacts',
        'notes': 'The named mister-skinnylegs plugin is run once for each matched folder named Default that holds a Web Data file; a Chromium profile under any other folder name is not read. Where a description names the cache, that is the cache folder this module locates from the profile path: cache/Cache/Cache_Data or cache/Cache under the package folder for a profile below app_chrome, and cache/WebView/Default/HTTP Cache/Cache_Data or cache/WebView/Default/HTTP Cache for a profile below a webview or xwalk folder. For any other profile location no cache folder is searched for. When no cache folder is located the plugin is run without one, and what each plugin returns in that case was not established here. A profile for which the plugin raises a database or value error is logged and skipped. A warning the Chromium reader issues through the logging module while the plugin runs, such as a cache file it could not open or damaged data in a LevelDB file that it skipped, is written to the log with the plugin name and profile path. The reader does not log everything it skips, so no warning does not establish that a profile was read in full. No rows does not establish that the site was not used.',
        'paths': '*/Default/Web Data',
        'output_types': ['html', 'lava', 'tsv'],
        'artifact_icon': 'globe',
    },
    'google_drive_thumbnails_msl_plugin': {
        'name': 'Browser Data - Google Drive Thumbnails (Mister Skinnylegs)',
        'description': 'Recovers Google Drive thumbnails from the cache',
        'author': 'Mister Skinnylegs Contributors',
        'creation_date': '2026-07-16',
        'last_update_date': '2026-12-04',
        'requirements': 'mister_skinnylegs @ git+https://github.com/cclgroupltd/mister-skinnylegs.git@v0.0.18',
        'category': 'MSL Web Artifacts',
        'notes': 'The named mister-skinnylegs plugin is run once for each matched folder named Default that holds a Web Data file; a Chromium profile under any other folder name is not read. Where a description names the cache, that is the cache folder this module locates from the profile path: cache/Cache/Cache_Data or cache/Cache under the package folder for a profile below app_chrome, and cache/WebView/Default/HTTP Cache/Cache_Data or cache/WebView/Default/HTTP Cache for a profile below a webview or xwalk folder. For any other profile location no cache folder is searched for. When no cache folder is located the plugin is run without one, and what each plugin returns in that case was not established here. A profile for which the plugin raises a database or value error is logged and skipped. A warning the Chromium reader issues through the logging module while the plugin runs, such as a cache file it could not open or damaged data in a LevelDB file that it skipped, is written to the log with the plugin name and profile path. The reader does not log everything it skips, so no warning does not establish that a profile was read in full. No rows does not establish that the site was not used.',
        'paths': '*/Default/Web Data',
        'output_types': ['html', 'lava', 'tsv'],
        'artifact_icon': 'globe',
    },
    'google_drive_usage_msl_plugin': {
        'name': 'Browser Data - Google Drive Usage (Mister Skinnylegs)',
        'description': 'Reports the ui:tabFirstStartTimeMsec Session Storage values held for drive.google.com, read as Unix milliseconds',
        'author': 'Mister Skinnylegs Contributors',
        'creation_date': '2026-07-16',
        'last_update_date': '2026-12-04',
        'requirements': 'mister_skinnylegs @ git+https://github.com/cclgroupltd/mister-skinnylegs.git@v0.0.18',
        'category': 'MSL Web Artifacts',
        'notes': 'The named mister-skinnylegs plugin is run once for each matched folder named Default that holds a Web Data file; a Chromium profile under any other folder name is not read. Where a description names the cache, that is the cache folder this module locates from the profile path: cache/Cache/Cache_Data or cache/Cache under the package folder for a profile below app_chrome, and cache/WebView/Default/HTTP Cache/Cache_Data or cache/WebView/Default/HTTP Cache for a profile below a webview or xwalk folder. For any other profile location no cache folder is searched for. When no cache folder is located the plugin is run without one, and what each plugin returns in that case was not established here. A profile for which the plugin raises a database or value error is logged and skipped. A warning the Chromium reader issues through the logging module while the plugin runs, such as a cache file it could not open or damaged data in a LevelDB file that it skipped, is written to the log with the plugin name and profile path. The reader does not log everything it skips, so no warning does not establish that a profile was read in full. No rows does not establish that the site was not used.',
        'paths': '*/Default/Web Data',
        'output_types': ['html', 'lava', 'tsv'],
        'artifact_icon': 'globe',
    },
    'google_searches_msl_plugin': {
        'name': 'Browser Data - Google searches (Mister Skinnylegs)',
        'description': 'Recovers google searches from URLs in history, session storage, cache',
        'author': 'Mister Skinnylegs Contributors',
        'creation_date': '2026-07-16',
        'last_update_date': '2026-12-04',
        'requirements': 'mister_skinnylegs @ git+https://github.com/cclgroupltd/mister-skinnylegs.git@v0.0.18',
        'category': 'MSL Web Artifacts',
        'notes': 'The named mister-skinnylegs plugin is run once for each matched folder named Default that holds a Web Data file; a Chromium profile under any other folder name is not read. Where a description names the cache, that is the cache folder this module locates from the profile path: cache/Cache/Cache_Data or cache/Cache under the package folder for a profile below app_chrome, and cache/WebView/Default/HTTP Cache/Cache_Data or cache/WebView/Default/HTTP Cache for a profile below a webview or xwalk folder. For any other profile location no cache folder is searched for. When no cache folder is located the plugin is run without one, and what each plugin returns in that case was not established here. A profile for which the plugin raises a database or value error is logged and skipped. A warning the Chromium reader issues through the logging module while the plugin runs, such as a cache file it could not open or damaged data in a LevelDB file that it skipped, is written to the log with the plugin name and profile path. The reader does not log everything it skips, so no warning does not establish that a profile was read in full. No rows does not establish that the site was not used.',
        'paths': '*/Default/Web Data',
        'output_types': ['html', 'lava', 'tsv'],
        'artifact_icon': 'globe',
    },
    'o365_sharepoint_recent_files_msl_plugin': {
        'name': 'Browser Data - O365-Sharepoint recent files (Mister Skinnylegs)',
        'description': 'Recovers recent files list and any thumbnails from API responses in the cache for Sharepoint and O365',
        'author': 'Mister Skinnylegs Contributors',
        'creation_date': '2026-07-16',
        'last_update_date': '2026-12-04',
        'requirements': 'mister_skinnylegs @ git+https://github.com/cclgroupltd/mister-skinnylegs.git@v0.0.18',
        'category': 'MSL Web Artifacts',
        'notes': 'The named mister-skinnylegs plugin is run once for each matched folder named Default that holds a Web Data file; a Chromium profile under any other folder name is not read. Where a description names the cache, that is the cache folder this module locates from the profile path: cache/Cache/Cache_Data or cache/Cache under the package folder for a profile below app_chrome, and cache/WebView/Default/HTTP Cache/Cache_Data or cache/WebView/Default/HTTP Cache for a profile below a webview or xwalk folder. For any other profile location no cache folder is searched for. When no cache folder is located the plugin is run without one, and what each plugin returns in that case was not established here. A profile for which the plugin raises a database or value error is logged and skipped. A warning the Chromium reader issues through the logging module while the plugin runs, such as a cache file it could not open or damaged data in a LevelDB file that it skipped, is written to the log with the plugin name and profile path. The reader does not log everything it skips, so no warning does not establish that a profile was read in full. No rows does not establish that the site was not used.',
        'paths': '*/Default/Web Data',
        'output_types': ['html', 'lava', 'tsv'],
        'artifact_icon': 'globe',
    },
    'o365_sharepoint_user_activity_msl_plugin': {
        'name': 'Browser Data - O365-Sharepoint user activity (Mister Skinnylegs)',
        'description': 'Reports cache, history and download records whose URLs match Sharepoint and O365 document view, edit session and download patterns',
        'author': 'Mister Skinnylegs Contributors',
        'creation_date': '2026-07-16',
        'last_update_date': '2026-12-04',
        'requirements': 'mister_skinnylegs @ git+https://github.com/cclgroupltd/mister-skinnylegs.git@v0.0.18',
        'category': 'MSL Web Artifacts',
        'notes': 'The named mister-skinnylegs plugin is run once for each matched folder named Default that holds a Web Data file; a Chromium profile under any other folder name is not read. Where a description names the cache, that is the cache folder this module locates from the profile path: cache/Cache/Cache_Data or cache/Cache under the package folder for a profile below app_chrome, and cache/WebView/Default/HTTP Cache/Cache_Data or cache/WebView/Default/HTTP Cache for a profile below a webview or xwalk folder. For any other profile location no cache folder is searched for. When no cache folder is located the plugin is run without one, and what each plugin returns in that case was not established here. A profile for which the plugin raises a database or value error is logged and skipped. A warning the Chromium reader issues through the logging module while the plugin runs, such as a cache file it could not open or damaged data in a LevelDB file that it skipped, is written to the log with the plugin name and profile path. The reader does not log everything it skips, so no warning does not establish that a profile was read in full. No rows does not establish that the site was not used.',
        'paths': '*/Default/Web Data',
        'output_types': ['html', 'lava', 'tsv'],
        'artifact_icon': 'globe',
    },
    'reddit_chat_messages_msl_plugin': {
        'name': 'Browser Data - Reddit Chat Messages (Mister Skinnylegs)',
        'description': 'Recovers Reddit chat messages from the Cache and IndexedDB',
        'author': 'Mister Skinnylegs Contributors',
        'creation_date': '2026-07-16',
        'last_update_date': '2026-12-04',
        'requirements': 'mister_skinnylegs @ git+https://github.com/cclgroupltd/mister-skinnylegs.git@v0.0.18',
        'category': 'MSL Web Artifacts',
        'notes': 'The named mister-skinnylegs plugin is run once for each matched folder named Default that holds a Web Data file; a Chromium profile under any other folder name is not read. Where a description names the cache, that is the cache folder this module locates from the profile path: cache/Cache/Cache_Data or cache/Cache under the package folder for a profile below app_chrome, and cache/WebView/Default/HTTP Cache/Cache_Data or cache/WebView/Default/HTTP Cache for a profile below a webview or xwalk folder. For any other profile location no cache folder is searched for. When no cache folder is located the plugin is run without one, and what each plugin returns in that case was not established here. A profile for which the plugin raises a database or value error is logged and skipped. A warning the Chromium reader issues through the logging module while the plugin runs, such as a cache file it could not open or damaged data in a LevelDB file that it skipped, is written to the log with the plugin name and profile path. The reader does not log everything it skips, so no warning does not establish that a profile was read in full. No rows does not establish that the site was not used.',
        'paths': '*/Default/Web Data',
        'output_types': ['html', 'lava', 'tsv'],
        'artifact_icon': 'globe',
    },
    'history_msl_plugin': {
        'name': 'Browser Data - History (Mister Skinnylegs)',
        'description': 'Reports the History records of each Chromium profile folder named Default that holds a Web Data file',
        'author': 'Mister Skinnylegs Contributors',
        'creation_date': '2026-07-16',
        'last_update_date': '2026-12-04',
        'requirements': 'mister_skinnylegs @ git+https://github.com/cclgroupltd/mister-skinnylegs.git@v0.0.18',
        'category': 'MSL Web Artifacts',
        'notes': 'The named mister-skinnylegs plugin is run once for each matched folder named Default that holds a Web Data file; a Chromium profile under any other folder name is not read. Where a description names the cache, that is the cache folder this module locates from the profile path: cache/Cache/Cache_Data or cache/Cache under the package folder for a profile below app_chrome, and cache/WebView/Default/HTTP Cache/Cache_Data or cache/WebView/Default/HTTP Cache for a profile below a webview or xwalk folder. For any other profile location no cache folder is searched for. When no cache folder is located the plugin is run without one, and what each plugin returns in that case was not established here. A profile for which the plugin raises a database or value error is logged and skipped. A warning the Chromium reader issues through the logging module while the plugin runs, such as a cache file it could not open or damaged data in a LevelDB file that it skipped, is written to the log with the plugin name and profile path. The reader does not log everything it skips, so no warning does not establish that a profile was read in full. No rows does not establish that the site was not used.',
        'paths': '*/Default/Web Data',
        'output_types': ['html', 'lava', 'tsv'],
        'artifact_icon': 'globe',
    },
    'downloads_msl_plugin': {
        'name': 'Browser Data - Downloads (Mister Skinnylegs)',
        'description': 'Dumps Download Records',
        'author': 'Mister Skinnylegs Contributors',
        'creation_date': '2026-07-16',
        'last_update_date': '2026-12-04',
        'requirements': 'mister_skinnylegs @ git+https://github.com/cclgroupltd/mister-skinnylegs.git@v0.0.18',
        'category': 'MSL Web Artifacts',
        'notes': 'The named mister-skinnylegs plugin is run once for each matched folder named Default that holds a Web Data file; a Chromium profile under any other folder name is not read. Where a description names the cache, that is the cache folder this module locates from the profile path: cache/Cache/Cache_Data or cache/Cache under the package folder for a profile below app_chrome, and cache/WebView/Default/HTTP Cache/Cache_Data or cache/WebView/Default/HTTP Cache for a profile below a webview or xwalk folder. For any other profile location no cache folder is searched for. When no cache folder is located the plugin is run without one, and what each plugin returns in that case was not established here. A profile for which the plugin raises a database or value error is logged and skipped. A warning the Chromium reader issues through the logging module while the plugin runs, such as a cache file it could not open or damaged data in a LevelDB file that it skipped, is written to the log with the plugin name and profile path. The reader does not log everything it skips, so no warning does not establish that a profile was read in full. No rows does not establish that the site was not used.',
        'paths': '*/Default/Web Data',
        'output_types': ['html', 'lava', 'tsv'],
        'artifact_icon': 'globe',
    },
    'localstorage_msl_plugin': {
        'name': 'Browser Data - Localstorage (Mister Skinnylegs)',
        'description': 'Dumps Localstorage Records',
        'author': 'Mister Skinnylegs Contributors',
        'creation_date': '2026-07-16',
        'last_update_date': '2026-12-04',
        'requirements': 'mister_skinnylegs @ git+https://github.com/cclgroupltd/mister-skinnylegs.git@v0.0.18',
        'category': 'MSL Web Artifacts',
        'notes': 'The named mister-skinnylegs plugin is run once for each matched folder named Default that holds a Web Data file; a Chromium profile under any other folder name is not read. Where a description names the cache, that is the cache folder this module locates from the profile path: cache/Cache/Cache_Data or cache/Cache under the package folder for a profile below app_chrome, and cache/WebView/Default/HTTP Cache/Cache_Data or cache/WebView/Default/HTTP Cache for a profile below a webview or xwalk folder. For any other profile location no cache folder is searched for. When no cache folder is located the plugin is run without one, and what each plugin returns in that case was not established here. A profile for which the plugin raises a database or value error is logged and skipped. A warning the Chromium reader issues through the logging module while the plugin runs, such as a cache file it could not open or damaged data in a LevelDB file that it skipped, is written to the log with the plugin name and profile path. The reader does not log everything it skips, so no warning does not establish that a profile was read in full. No rows does not establish that the site was not used.',
        'paths': '*/Default/Web Data',
        'output_types': ['html', 'lava', 'tsv'],
        'artifact_icon': 'globe',
    },
    'sessionstorage_msl_plugin': {
        'name': 'Browser Data - Sessionstorage (Mister Skinnylegs)',
        'description': 'Dumps Sessionstorage Records',
        'author': 'Mister Skinnylegs Contributors',
        'creation_date': '2026-07-16',
        'last_update_date': '2026-12-04',
        'requirements': 'mister_skinnylegs @ git+https://github.com/cclgroupltd/mister-skinnylegs.git@v0.0.18',
        'category': 'MSL Web Artifacts',
        'notes': 'The named mister-skinnylegs plugin is run once for each matched folder named Default that holds a Web Data file; a Chromium profile under any other folder name is not read. Where a description names the cache, that is the cache folder this module locates from the profile path: cache/Cache/Cache_Data or cache/Cache under the package folder for a profile below app_chrome, and cache/WebView/Default/HTTP Cache/Cache_Data or cache/WebView/Default/HTTP Cache for a profile below a webview or xwalk folder. For any other profile location no cache folder is searched for. When no cache folder is located the plugin is run without one, and what each plugin returns in that case was not established here. A profile for which the plugin raises a database or value error is logged and skipped. A warning the Chromium reader issues through the logging module while the plugin runs, such as a cache file it could not open or damaged data in a LevelDB file that it skipped, is written to the log with the plugin name and profile path. The reader does not log everything it skips, so no warning does not establish that a profile was read in full. No rows does not establish that the site was not used.',
        'paths': '*/Default/Web Data',
        'output_types': ['html', 'lava', 'tsv'],
        'artifact_icon': 'globe',
    },
}

import io
import logging
import pathlib
import re
import sqlite3

from scripts.ilapfuncs import artifact_processor, logfunc, check_in_embedded_media
from scripts.context import Context
from scripts.artifacts.storagePathViews import unique_files

try:
    import mister_skinnylegs.util.profile_folder_protocols
    from mister_skinnylegs import MisterSkinnylegs, iter_plugins, BrowserType
    from mister_skinnylegs.util import ArtifactStorage, ArtifactStorageBinaryStream, ArtifactStorageTextStream
    _MSL_AVAILABLE = True
except (ImportError, TypeError) as _msl_import_error:
    # Without the guard a missing/broken mister_skinnylegs install would raise during
    # plugin discovery and abort loading of ALL ALEAPP artifacts, not just these.
    # TypeError: on Python 3.10, ccl_mozilla_reader before eb5053d (2026-10-27) has
    # 'enum.auto(),' with a stray trailing comma in its StructuredDataType enum (a tuple
    # value 3.10 cannot resolve). The lock pins a fixed commit; an unpinned install may not.
    _MSL_AVAILABLE = False
    logfunc(f"Mister Skinnylegs package not available, browser artifacts disabled: {_msl_import_error}")
    __artifacts_v2__ = {}
    ArtifactStorage = ArtifactStorageBinaryStream = ArtifactStorageTextStream = object


class _ReaderWarningsToLog(logging.Handler):
    """Writes the warnings of the ccl Chromium reader to the case log, naming the plugin and profile.

    The reader reports what it reads past and leaves out (a simple cache file it cannot open, a
    damaged LevelDB block) through the logging module, which ALEAPP does not otherwise send to the
    case log.
    """

    def __init__(self, plugin_name: str, rel_profile_path: str):
        super().__init__(logging.WARNING)
        self._prefix = f"{plugin_name} running against {rel_profile_path}"

    def emit(self, record):
        try:
            message = record.getMessage()
        except (TypeError, ValueError):
            message = str(record.msg)
        logfunc(f"Warning from the Chromium reader ({record.name}) for {self._prefix}: {message}")


_READER_LOGGER = logging.getLogger("ccl_chromium_reader")


class ProfileFolderType:
    app_chrome = 1
    webview = 2


PROFILE_PATH_ROW_HEADER = "Profile Path"

# Profile folders whose type couldn't be determined; module-level so the warning
# logs once per run instead of once per artifact (28+ times)
_unknown_profile_folders_warned = set()

func_to_msl = {
    'binance_user_details_msl_plugin': 'Binance User Details',
    'binance_balances_msl_plugin': 'Binance Balances',
    'bing_searches_msl_plugin': 'Bing searches',
    'chatgpt_chat_information_msl_plugin': 'ChatGPT Chat Information',
    'chatgpt_user_information_msl_plugin': 'ChatGPT User Information',
    'coinbase_payment_methods_msl_plugin': 'Coinbase Payment Methods',
    'coinbase_user_details_msl_plugin': 'Coinbase User Details',
    'coinbase_balances_msl_plugin': 'Coinbase Balances',
    'coinbase_transactions_msl_plugin': 'Coinbase Transactions',
    'deepseek_user_information_msl_plugin': 'DeepSeek User Information',
    'deepseek_chat_session_information_msl_plugin': 'DeepSeek Chat Session Information',
    'deepseek_chat_messages_msl_plugin': 'DeepSeek Chat Messages',
    'discord_chat_messages_msl_plugin': 'Discord Chat Messages',
    'dropbox_session_storage_user_activity_msl_plugin': 'Dropbox Session Storage User Activity',
    'dropbox_file_system_msl_plugin': 'Dropbox File System',
    'dropbox_thumbnails_msl_plugin': 'Dropbox Thumbnails',
    'duckduckgo_searches_msl_plugin': 'Duckduckgo searches',
    'google_drive_files_and_folders_msl_plugin': 'Google Drive Files and Folders',
    'google_drive_thumbnails_msl_plugin': 'Google Drive Thumbnails',
    'google_drive_usage_msl_plugin': 'Google Drive Usage',
    'google_searches_msl_plugin': 'Google searches',
    'o365_sharepoint_recent_files_msl_plugin': 'O365-Sharepoint recent files',
    'o365_sharepoint_user_activity_msl_plugin': 'O365-Sharepoint user activity',
    'reddit_chat_messages_msl_plugin': 'Reddit Chat Messages',
    'history_msl_plugin': 'History',
    'downloads_msl_plugin': 'Downloads',
    'localstorage_msl_plugin': 'Localstorage',
    'sessionstorage_msl_plugin': 'Sessionstorage',
}


_SPEC_LOOKUP = {
    skinny_plugin.name: skinny_plugin for skinny_plugin, _ in iter_plugins()
} if _MSL_AVAILABLE else {}


class LeappArtifactStorageBinaryStream(ArtifactStorageBinaryStream):
    def __init__(self, source_file: str):
        super().__init__(source_file)
        self._stream = io.BytesIO()
        self._reference = None

    def write(self, data: bytes) -> int:
        return self._stream.write(data)

    def close(self) -> None:
        self._reference = check_in_embedded_media(self.source_file, self._stream.getvalue())
        self._stream.close()

    def get_file_location_reference(self) -> str:
        if not self._reference:
            raise ValueError("stream is not closed and completed")
        return self._reference

    def __enter__(self) -> "ArtifactStorageBinaryStream":
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()


class LeappArtifactStorageTextStream(ArtifactStorageTextStream):
    def __init__(self, source_file: str):
        super().__init__(source_file)
        self._stream = io.StringIO()
        self._reference = None

    def write(self, data: str) -> int:
        return self._stream.write(data)

    def close(self) -> None:
        self._reference = check_in_embedded_media(self.source_file, self._stream.getvalue().encode("utf-8"))
        self._stream.close()

    def get_file_location_reference(self) -> str:
        if not self._reference:
            raise ValueError("stream is not closed and completed")
        return self._reference

    def __enter__(self) -> "ArtifactStorageTextStream":
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()


class LeappArtifactStorage(ArtifactStorage):
    # file_name is required by the mister_skinnylegs ArtifactStorage interface
    def get_binary_stream(self, file_name: str, source_file: str) -> ArtifactStorageBinaryStream:  # pylint: disable=unused-argument
        return LeappArtifactStorageBinaryStream(source_file)

    def get_text_stream(self, file_name: str, source_file: str) -> ArtifactStorageTextStream:  # pylint: disable=unused-argument
        return LeappArtifactStorageTextStream(source_file)


@artifact_processor
def binance_user_details_msl_plugin(context):
    return process(func_to_msl["binance_user_details_msl_plugin"], context)


@artifact_processor
def binance_balances_msl_plugin(context):
    return process(func_to_msl["binance_balances_msl_plugin"], context)


@artifact_processor
def bing_searches_msl_plugin(context):
    return process(func_to_msl["bing_searches_msl_plugin"], context)


@artifact_processor
def chatgpt_chat_information_msl_plugin(context):
    return process(func_to_msl["chatgpt_chat_information_msl_plugin"], context)


@artifact_processor
def chatgpt_user_information_msl_plugin(context):
    return process(func_to_msl["chatgpt_user_information_msl_plugin"], context)


@artifact_processor
def coinbase_payment_methods_msl_plugin(context):
    return process(func_to_msl["coinbase_payment_methods_msl_plugin"], context)


@artifact_processor
def coinbase_user_details_msl_plugin(context):
    return process(func_to_msl["coinbase_user_details_msl_plugin"], context)


@artifact_processor
def coinbase_balances_msl_plugin(context):
    return process(func_to_msl["coinbase_balances_msl_plugin"], context)


@artifact_processor
def coinbase_transactions_msl_plugin(context):
    return process(func_to_msl["coinbase_transactions_msl_plugin"], context)


@artifact_processor
def deepseek_user_information_msl_plugin(context):
    return process(func_to_msl["deepseek_user_information_msl_plugin"], context)


@artifact_processor
def deepseek_chat_session_information_msl_plugin(context):
    return process(func_to_msl["deepseek_chat_session_information_msl_plugin"], context)


@artifact_processor
def deepseek_chat_messages_msl_plugin(context):
    return process(func_to_msl["deepseek_chat_messages_msl_plugin"], context)


@artifact_processor
def discord_chat_messages_msl_plugin(context):
    return process(func_to_msl["discord_chat_messages_msl_plugin"], context)


@artifact_processor
def dropbox_session_storage_user_activity_msl_plugin(context):
    return process(func_to_msl["dropbox_session_storage_user_activity_msl_plugin"], context)


@artifact_processor
def dropbox_file_system_msl_plugin(context):
    return process(func_to_msl["dropbox_file_system_msl_plugin"], context)


@artifact_processor
def dropbox_thumbnails_msl_plugin(context):
    return process(func_to_msl["dropbox_thumbnails_msl_plugin"], context)


@artifact_processor
def duckduckgo_searches_msl_plugin(context):
    return process(func_to_msl["duckduckgo_searches_msl_plugin"], context)


@artifact_processor
def google_drive_files_and_folders_msl_plugin(context):
    return process(func_to_msl["google_drive_files_and_folders_msl_plugin"], context)


@artifact_processor
def google_drive_thumbnails_msl_plugin(context):
    return process(func_to_msl["google_drive_thumbnails_msl_plugin"], context)


@artifact_processor
def google_drive_usage_msl_plugin(context):
    return process(func_to_msl["google_drive_usage_msl_plugin"], context)


@artifact_processor
def google_searches_msl_plugin(context):
    return process(func_to_msl["google_searches_msl_plugin"], context)


@artifact_processor
def o365_sharepoint_recent_files_msl_plugin(context):
    return process(func_to_msl["o365_sharepoint_recent_files_msl_plugin"], context)


@artifact_processor
def o365_sharepoint_user_activity_msl_plugin(context):
    return process(func_to_msl["o365_sharepoint_user_activity_msl_plugin"], context)


@artifact_processor
def reddit_chat_messages_msl_plugin(context):
    return process(func_to_msl["reddit_chat_messages_msl_plugin"], context)


@artifact_processor
def history_msl_plugin(context):
    return process(func_to_msl["history_msl_plugin"], context)


@artifact_processor
def downloads_msl_plugin(context):
    return process(func_to_msl["downloads_msl_plugin"], context)


@artifact_processor
def localstorage_msl_plugin(context):
    return process(func_to_msl["localstorage_msl_plugin"], context)


@artifact_processor
def sessionstorage_msl_plugin(context):
    return process(func_to_msl["sessionstorage_msl_plugin"], context)


def process(plugin_name: str, context: Context):
    data_headers = [PROFILE_PATH_ROW_HEADER]
    data_rows = []
    source_files = []
    seeker = context.get_seeker()
    for hit_path in unique_files(context):
        profile_folder = pathlib.Path(hit_path).parent

        # force the seeker to get what we need for processing
        rel_profile_path = context.get_relative_path(str(profile_folder))
        #seeker.search(str(pathlib.Path("*", rel_profile_path, "**")))
        seeker.search(str(pathlib.Path("*", rel_profile_path, "Session Storage", "**")))
        seeker.search(str(pathlib.Path("*", rel_profile_path, "Local Storage", "**")))
        seeker.search(str(pathlib.Path("*", rel_profile_path, "IndexedDB", "**")))
        seeker.search(str(pathlib.Path("*", rel_profile_path, "History")))
        seeker.search(str(pathlib.Path("*", rel_profile_path, "IndexedDB", "shared_proto_db")))

        # We have to attempt to locate the cache folder as we don't know what app we're looking at
        # On modern devices they should be at:
        #   <package folder>/cache/Cache/Cache_Data
        #   <package folder>/cache/WebView/Default/HTTP Cache/Cache_Data
        # On older devices they will be at:
        #  <package folder>/cache/Cache
        #  <package folder>/cache/WebView/Default/HTTP Cache

        path_parts = list(pathlib.Path(rel_profile_path).parts)
        profile_folder_type = None
        while path_parts:
            part = path_parts.pop()
            if part == "app_chrome":
                profile_folder_type = ProfileFolderType.app_chrome
                break
            elif re.match(r"^app_\w*webview", part) or re.match(r"^app_xwalk", part):
                # app_xwalk_*: Crosswalk-based webviews (e.g. WeChat) use a Chromium
                # profile layout; treat as webview so cache discovery is attempted
                profile_folder_type = ProfileFolderType.webview
                break

        package_path_hopefully = pathlib.Path(*path_parts)
        cache_path = None
        cache_rel_path = None
        if profile_folder_type is None:
            if rel_profile_path not in _unknown_profile_folders_warned:
                _unknown_profile_folders_warned.add(rel_profile_path)
                logfunc(f"Couldn't determine a browser profile folder type for {rel_profile_path}")
        else:
            # Try Modern location first
            if profile_folder_type == ProfileFolderType.app_chrome:
                cache_rel_path = package_path_hopefully / "cache" / "Cache" / "Cache_Data"
            elif profile_folder_type == ProfileFolderType.webview:
                cache_rel_path = package_path_hopefully / "cache" / "WebView" / "Default" / "HTTP Cache" / "Cache_Data"

            dir_set = {pathlib.Path(x).parent for x in seeker.search(str("*" / cache_rel_path / "*")) if pathlib.Path(x).is_file()}
            for d in dir_set:
                if d.name == "Cache_Data":
                    cache_path = d
                    break

            if not cache_path:
                # Try legacy location
                if profile_folder_type == ProfileFolderType.app_chrome:
                    cache_rel_path = package_path_hopefully / "cache" / "Cache"
                elif profile_folder_type == ProfileFolderType.webview:
                    cache_rel_path = package_path_hopefully / "cache" / "WebView" / "Default" / "HTTP Cache"

                dir_set = {pathlib.Path(x).parent for x in seeker.search(str("*" / cache_rel_path / "*")) if
                           pathlib.Path(x).is_file()}
                for d in dir_set:
                    if ((profile_folder_type == ProfileFolderType.app_chrome and d.name == "Cache")
                            or (profile_folder_type == ProfileFolderType.webview and d.name == "HTTP Cache")):
                        cache_path = d
                        break

        spec = _SPEC_LOOKUP[plugin_name]
        context.get_output_params()
        reader_warnings = _ReaderWarningsToLog(spec.name, rel_profile_path)
        _READER_LOGGER.addHandler(reader_warnings)
        try:
            result = MisterSkinnylegs.run_plugin_on_path(
                spec=spec,
                profile_path=profile_folder,
                cache_path=cache_path,
                browser_type=BrowserType.chromium,
                storage=LeappArtifactStorage(),
                log_callback=logfunc)
        except (sqlite3.Error, ValueError) as ex:
            logfunc(f"Error from {spec.name} running against {rel_profile_path}: {ex}, skipping")
            continue
        finally:
            _READER_LOGGER.removeHandler(reader_warnings)

        if not result.result:
            continue

        if not isinstance(result.result, list):
            raise ValueError("Can't deal with non-list results currently - contact mister_skinnylegs devs")

        for o in result.result:
            if not isinstance(o, dict):
                raise ValueError(
                    "Can't deal with anything but dictionaries results currently - contact mister_skinnylegs devs")

            for k in o.keys():
                if k not in data_headers and (k, "media") not in data_headers:
                    if k in (spec.media_field_names or []):
                        data_headers.append((k, "media"))
                    else:
                        data_headers.append(k)

            o[PROFILE_PATH_ROW_HEADER] = rel_profile_path  # add the profile path in for reporting
            row = []
            for header in data_headers:
                key = header[0] if isinstance(header, tuple) else header
                value = o.get(key)
                if isinstance(value, mister_skinnylegs.util.profile_folder_protocols.ArtifactLocationProtocol):
                    value = value.friendly_string
                row.append(value)
            data_rows.append(tuple(row))
            if profile_folder not in source_files:
                source_files.append(profile_folder)

    # Headers can grow while rows are collected, so pad earlier (shorter) rows to keep
    # every row aligned with the final header list
    data_rows = [row + (None,) * (len(data_headers) - len(row)) for row in data_rows]

    # Newline-joined so artifact_processor can relativize each path individually
    return data_headers, data_rows, "\n".join(str(x) for x in source_files)

