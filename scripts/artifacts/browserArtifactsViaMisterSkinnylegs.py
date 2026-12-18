__artifacts_v2__ = {
    'binance_user_details_msl_plugin': {
        'name': 'Browser Data - Binance User Details (Mister Skinnylegs)',
        'description': 'Recovers Binance User Details records from the Chromium cache folder this module locates for the profile; when it cannot locate one, no cache records are read',
        'author': 'Mister Skinnylegs Contributors',
        'creation_date': '2026-07-16',
        'last_update_date': '2026-12-17',
        'requirements': 'mister_skinnylegs @ git+https://github.com/cclgroupltd/mister-skinnylegs.git@482e7b37c6f8ac4fcf44e4046d00c9e4571f304f',
        'category': 'MSL Web Artifacts',
        'notes': 'The named mister-skinnylegs plugin is run once for each matched Chromium profile folder. A folder named Default is matched when it holds a Web Data file, or when it lies anywhere below a folder whose name starts with app_ (such as app_webview) and holds a History file or the CURRENT file of a Local Storage, Session Storage, IndexedDB or shared_proto_db LevelDB folder. Where an extraction holds the same profile folder under more than one storage path, only the copy under the path this module ranks first (data/data before data/user/0 and data_mirror) is read, and a store present only under another path is not read. A Chromium profile under any other folder name is not read. Where a description names the cache, that is the cache folder this module locates from the profile path: cache/Cache/Cache_Data or cache/Cache under the package folder for a profile below app_chrome, and cache/WebView/Default/HTTP Cache/Cache_Data or cache/WebView/Default/HTTP Cache for a profile below a webview or xwalk folder. For any other profile location no cache folder is searched for. When no cache folder is located the plugin is given none, and the Chromium reader then reads Cache/Cache_Data inside the profile folder if that folder is in the staged copy (this module does not request it); what each plugin returns in that case was not established here. A profile for which the plugin raises a database or value error is logged and skipped. A warning the Chromium reader issues through the logging module while the plugin runs, such as a cache file it could not open or damaged data in a LevelDB file that it skipped, is written to the log with the plugin name and profile path. The reader does not log everything it skips, so no warning does not establish that a profile was read in full. No rows does not establish that the site was not used.',
        'paths': ('*/Default/Web Data', '*/app_*/Default/History', '*/app_*/Default/Local Storage/leveldb/CURRENT',
                  '*/app_*/Default/Session Storage/CURRENT', '*/app_*/Default/IndexedDB/*/CURRENT',
                  '*/app_*/Default/shared_proto_db/CURRENT'),
        'output_types': ['html', 'lava', 'tsv'],
        'artifact_icon': 'globe',
    },
    'binance_balances_msl_plugin': {
        'name': 'Browser Data - Binance Balances (Mister Skinnylegs)',
        'description': 'Recovers Binance Balance records from the Cache',
        'author': 'Mister Skinnylegs Contributors',
        'creation_date': '2026-07-16',
        'last_update_date': '2026-12-17',
        'requirements': 'mister_skinnylegs @ git+https://github.com/cclgroupltd/mister-skinnylegs.git@482e7b37c6f8ac4fcf44e4046d00c9e4571f304f',
        'category': 'MSL Web Artifacts',
        'notes': 'The named mister-skinnylegs plugin is run once for each matched Chromium profile folder. A folder named Default is matched when it holds a Web Data file, or when it lies anywhere below a folder whose name starts with app_ (such as app_webview) and holds a History file or the CURRENT file of a Local Storage, Session Storage, IndexedDB or shared_proto_db LevelDB folder. Where an extraction holds the same profile folder under more than one storage path, only the copy under the path this module ranks first (data/data before data/user/0 and data_mirror) is read, and a store present only under another path is not read. A Chromium profile under any other folder name is not read. Where a description names the cache, that is the cache folder this module locates from the profile path: cache/Cache/Cache_Data or cache/Cache under the package folder for a profile below app_chrome, and cache/WebView/Default/HTTP Cache/Cache_Data or cache/WebView/Default/HTTP Cache for a profile below a webview or xwalk folder. For any other profile location no cache folder is searched for. When no cache folder is located the plugin is given none, and the Chromium reader then reads Cache/Cache_Data inside the profile folder if that folder is in the staged copy (this module does not request it); what each plugin returns in that case was not established here. A profile for which the plugin raises a database or value error is logged and skipped. A warning the Chromium reader issues through the logging module while the plugin runs, such as a cache file it could not open or damaged data in a LevelDB file that it skipped, is written to the log with the plugin name and profile path. The reader does not log everything it skips, so no warning does not establish that a profile was read in full. No rows does not establish that the site was not used.',
        'paths': ('*/Default/Web Data', '*/app_*/Default/History', '*/app_*/Default/Local Storage/leveldb/CURRENT',
                  '*/app_*/Default/Session Storage/CURRENT', '*/app_*/Default/IndexedDB/*/CURRENT',
                  '*/app_*/Default/shared_proto_db/CURRENT'),
        'output_types': ['html', 'lava', 'tsv'],
        'artifact_icon': 'globe',
    },
    'bing_searches_msl_plugin': {
        'name': 'Browser Data - Bing searches (Mister Skinnylegs)',
        'description': 'Recovers Bing searches from URLs in history, cache',
        'author': 'Mister Skinnylegs Contributors',
        'creation_date': '2026-07-16',
        'last_update_date': '2026-12-17',
        'requirements': 'mister_skinnylegs @ git+https://github.com/cclgroupltd/mister-skinnylegs.git@482e7b37c6f8ac4fcf44e4046d00c9e4571f304f',
        'category': 'MSL Web Artifacts',
        'notes': 'The named mister-skinnylegs plugin is run once for each matched Chromium profile folder. A folder named Default is matched when it holds a Web Data file, or when it lies anywhere below a folder whose name starts with app_ (such as app_webview) and holds a History file or the CURRENT file of a Local Storage, Session Storage, IndexedDB or shared_proto_db LevelDB folder. Where an extraction holds the same profile folder under more than one storage path, only the copy under the path this module ranks first (data/data before data/user/0 and data_mirror) is read, and a store present only under another path is not read. A Chromium profile under any other folder name is not read. Where a description names the cache, that is the cache folder this module locates from the profile path: cache/Cache/Cache_Data or cache/Cache under the package folder for a profile below app_chrome, and cache/WebView/Default/HTTP Cache/Cache_Data or cache/WebView/Default/HTTP Cache for a profile below a webview or xwalk folder. For any other profile location no cache folder is searched for. When no cache folder is located the plugin is given none, and the Chromium reader then reads Cache/Cache_Data inside the profile folder if that folder is in the staged copy (this module does not request it); what each plugin returns in that case was not established here. A profile for which the plugin raises a database or value error is logged and skipped. A warning the Chromium reader issues through the logging module while the plugin runs, such as a cache file it could not open or damaged data in a LevelDB file that it skipped, is written to the log with the plugin name and profile path. The reader does not log everything it skips, so no warning does not establish that a profile was read in full. No rows does not establish that the site was not used. The timestamp column is a History visit time or a cache request time. Chromium stores the History visit and cache request times as a count from 1601-01-01 00:00:00 UTC (https://github.com/chromium/chromium/blob/49d8f5e58b78cc88a965952b2f242decd4347200/base/time/time.h#L5-L7), in microseconds (https://github.com/chromium/chromium/blob/49d8f5e58b78cc88a965952b2f242decd4347200/components/history/core/browser/visit_database.cc#L276, https://github.com/chromium/chromium/blob/49d8f5e58b78cc88a965952b2f242decd4347200/sql/statement.cc#L555-L561; https://github.com/chromium/chromium/blob/49d8f5e58b78cc88a965952b2f242decd4347200/net/http/http_response_info.cc#L526-L527). The pinned Chromium reader (ccl_chromium_reader 9e02ddf7, requirements-msl-lock.txt) decodes them into a time with no zone, and this module reports it as UTC. A time of exactly 1601-01-01 00:00:00, which the reader gives for a stored 0, is left empty. LAVA holds these times to the whole second; the TSV and HTML reports keep the fraction. The typed time columns are placed first.',
        'paths': ('*/Default/Web Data', '*/app_*/Default/History', '*/app_*/Default/Local Storage/leveldb/CURRENT',
                  '*/app_*/Default/Session Storage/CURRENT', '*/app_*/Default/IndexedDB/*/CURRENT',
                  '*/app_*/Default/shared_proto_db/CURRENT'),
        'output_types': ['html', 'lava', 'tsv'],
        'artifact_icon': 'globe',
    },
    'chatgpt_chat_information_msl_plugin': {
        'name': 'Browser Data - ChatGPT Chat Information (Mister Skinnylegs)',
        'description': 'Recovers ChatGPT chat information from History and Cache',
        'author': 'Mister Skinnylegs Contributors',
        'creation_date': '2026-07-16',
        'last_update_date': '2026-12-17',
        'requirements': 'mister_skinnylegs @ git+https://github.com/cclgroupltd/mister-skinnylegs.git@482e7b37c6f8ac4fcf44e4046d00c9e4571f304f',
        'category': 'MSL Web Artifacts',
        'notes': 'The named mister-skinnylegs plugin is run once for each matched Chromium profile folder. A folder named Default is matched when it holds a Web Data file, or when it lies anywhere below a folder whose name starts with app_ (such as app_webview) and holds a History file or the CURRENT file of a Local Storage, Session Storage, IndexedDB or shared_proto_db LevelDB folder. Where an extraction holds the same profile folder under more than one storage path, only the copy under the path this module ranks first (data/data before data/user/0 and data_mirror) is read, and a store present only under another path is not read. A Chromium profile under any other folder name is not read. Where a description names the cache, that is the cache folder this module locates from the profile path: cache/Cache/Cache_Data or cache/Cache under the package folder for a profile below app_chrome, and cache/WebView/Default/HTTP Cache/Cache_Data or cache/WebView/Default/HTTP Cache for a profile below a webview or xwalk folder. For any other profile location no cache folder is searched for. When no cache folder is located the plugin is given none, and the Chromium reader then reads Cache/Cache_Data inside the profile folder if that folder is in the staged copy (this module does not request it); what each plugin returns in that case was not established here. A profile for which the plugin raises a database or value error is logged and skipped. A warning the Chromium reader issues through the logging module while the plugin runs, such as a cache file it could not open or damaged data in a LevelDB file that it skipped, is written to the log with the plugin name and profile path. The reader does not log everything it skips, so no warning does not establish that a profile was read in full. No rows does not establish that the site was not used. The History Timestamp column is a History visit time; on a row from the cache it is empty (the plugin gives N/A there). Chromium stores the History visit time as a count from 1601-01-01 00:00:00 UTC (https://github.com/chromium/chromium/blob/49d8f5e58b78cc88a965952b2f242decd4347200/base/time/time.h#L5-L7), in microseconds (https://github.com/chromium/chromium/blob/49d8f5e58b78cc88a965952b2f242decd4347200/components/history/core/browser/visit_database.cc#L276, https://github.com/chromium/chromium/blob/49d8f5e58b78cc88a965952b2f242decd4347200/sql/statement.cc#L555-L561). The pinned Chromium reader (ccl_chromium_reader 9e02ddf7, requirements-msl-lock.txt) decodes them into a time with no zone, and this module reports it as UTC. A time of exactly 1601-01-01 00:00:00, which the reader gives for a stored 0, is left empty. LAVA holds these times to the whole second; the TSV and HTML reports keep the fraction. The typed time columns are placed first. Chat Created Time and Chat Updated Time are the values in the cached response, as the plugin gives them, and are not typed as times; on a row from History the plugin gives the text Unknown.',
        'paths': ('*/Default/Web Data', '*/app_*/Default/History', '*/app_*/Default/Local Storage/leveldb/CURRENT',
                  '*/app_*/Default/Session Storage/CURRENT', '*/app_*/Default/IndexedDB/*/CURRENT',
                  '*/app_*/Default/shared_proto_db/CURRENT'),
        'output_types': ['html', 'lava', 'tsv'],
        'artifact_icon': 'globe',
    },
    'chatgpt_user_information_msl_plugin': {
        'name': 'Browser Data - ChatGPT User Information (Mister Skinnylegs)',
        'description': 'Recovers ChatGPT user information from Cache',
        'author': 'Mister Skinnylegs Contributors',
        'creation_date': '2026-07-16',
        'last_update_date': '2026-12-17',
        'requirements': 'mister_skinnylegs @ git+https://github.com/cclgroupltd/mister-skinnylegs.git@482e7b37c6f8ac4fcf44e4046d00c9e4571f304f',
        'category': 'MSL Web Artifacts',
        'notes': 'The named mister-skinnylegs plugin is run once for each matched Chromium profile folder. A folder named Default is matched when it holds a Web Data file, or when it lies anywhere below a folder whose name starts with app_ (such as app_webview) and holds a History file or the CURRENT file of a Local Storage, Session Storage, IndexedDB or shared_proto_db LevelDB folder. Where an extraction holds the same profile folder under more than one storage path, only the copy under the path this module ranks first (data/data before data/user/0 and data_mirror) is read, and a store present only under another path is not read. A Chromium profile under any other folder name is not read. Where a description names the cache, that is the cache folder this module locates from the profile path: cache/Cache/Cache_Data or cache/Cache under the package folder for a profile below app_chrome, and cache/WebView/Default/HTTP Cache/Cache_Data or cache/WebView/Default/HTTP Cache for a profile below a webview or xwalk folder. For any other profile location no cache folder is searched for. When no cache folder is located the plugin is given none, and the Chromium reader then reads Cache/Cache_Data inside the profile folder if that folder is in the staged copy (this module does not request it); what each plugin returns in that case was not established here. A profile for which the plugin raises a database or value error is logged and skipped. A warning the Chromium reader issues through the logging module while the plugin runs, such as a cache file it could not open or damaged data in a LevelDB file that it skipped, is written to the log with the plugin name and profile path. The reader does not log everything it skips, so no warning does not establish that a profile was read in full. No rows does not establish that the site was not used.',
        'paths': ('*/Default/Web Data', '*/app_*/Default/History', '*/app_*/Default/Local Storage/leveldb/CURRENT',
                  '*/app_*/Default/Session Storage/CURRENT', '*/app_*/Default/IndexedDB/*/CURRENT',
                  '*/app_*/Default/shared_proto_db/CURRENT'),
        'output_types': ['html', 'lava', 'tsv'],
        'artifact_icon': 'globe',
    },
    'coinbase_payment_methods_msl_plugin': {
        'name': 'Browser Data - Coinbase Payment Methods (Mister Skinnylegs)',
        'description': 'Recovers Coinbase Payment Methods records from the Cache',
        'author': 'Mister Skinnylegs Contributors',
        'creation_date': '2026-07-16',
        'last_update_date': '2026-12-17',
        'requirements': 'mister_skinnylegs @ git+https://github.com/cclgroupltd/mister-skinnylegs.git@482e7b37c6f8ac4fcf44e4046d00c9e4571f304f',
        'category': 'MSL Web Artifacts',
        'notes': 'The named mister-skinnylegs plugin is run once for each matched Chromium profile folder. A folder named Default is matched when it holds a Web Data file, or when it lies anywhere below a folder whose name starts with app_ (such as app_webview) and holds a History file or the CURRENT file of a Local Storage, Session Storage, IndexedDB or shared_proto_db LevelDB folder. Where an extraction holds the same profile folder under more than one storage path, only the copy under the path this module ranks first (data/data before data/user/0 and data_mirror) is read, and a store present only under another path is not read. A Chromium profile under any other folder name is not read. Where a description names the cache, that is the cache folder this module locates from the profile path: cache/Cache/Cache_Data or cache/Cache under the package folder for a profile below app_chrome, and cache/WebView/Default/HTTP Cache/Cache_Data or cache/WebView/Default/HTTP Cache for a profile below a webview or xwalk folder. For any other profile location no cache folder is searched for. When no cache folder is located the plugin is given none, and the Chromium reader then reads Cache/Cache_Data inside the profile folder if that folder is in the staged copy (this module does not request it); what each plugin returns in that case was not established here. A profile for which the plugin raises a database or value error is logged and skipped. A warning the Chromium reader issues through the logging module while the plugin runs, such as a cache file it could not open or damaged data in a LevelDB file that it skipped, is written to the log with the plugin name and profile path. The reader does not log everything it skips, so no warning does not establish that a profile was read in full. No rows does not establish that the site was not used.',
        'paths': ('*/Default/Web Data', '*/app_*/Default/History', '*/app_*/Default/Local Storage/leveldb/CURRENT',
                  '*/app_*/Default/Session Storage/CURRENT', '*/app_*/Default/IndexedDB/*/CURRENT',
                  '*/app_*/Default/shared_proto_db/CURRENT'),
        'output_types': ['html', 'lava', 'tsv'],
        'artifact_icon': 'globe',
    },
    'coinbase_user_details_msl_plugin': {
        'name': 'Browser Data - Coinbase User Details (Mister Skinnylegs)',
        'description': 'Recovers Coinbase User Details records from the Cache',
        'author': 'Mister Skinnylegs Contributors',
        'creation_date': '2026-07-16',
        'last_update_date': '2026-12-17',
        'requirements': 'mister_skinnylegs @ git+https://github.com/cclgroupltd/mister-skinnylegs.git@482e7b37c6f8ac4fcf44e4046d00c9e4571f304f',
        'category': 'MSL Web Artifacts',
        'notes': 'The named mister-skinnylegs plugin is run once for each matched Chromium profile folder. A folder named Default is matched when it holds a Web Data file, or when it lies anywhere below a folder whose name starts with app_ (such as app_webview) and holds a History file or the CURRENT file of a Local Storage, Session Storage, IndexedDB or shared_proto_db LevelDB folder. Where an extraction holds the same profile folder under more than one storage path, only the copy under the path this module ranks first (data/data before data/user/0 and data_mirror) is read, and a store present only under another path is not read. A Chromium profile under any other folder name is not read. Where a description names the cache, that is the cache folder this module locates from the profile path: cache/Cache/Cache_Data or cache/Cache under the package folder for a profile below app_chrome, and cache/WebView/Default/HTTP Cache/Cache_Data or cache/WebView/Default/HTTP Cache for a profile below a webview or xwalk folder. For any other profile location no cache folder is searched for. When no cache folder is located the plugin is given none, and the Chromium reader then reads Cache/Cache_Data inside the profile folder if that folder is in the staged copy (this module does not request it); what each plugin returns in that case was not established here. A profile for which the plugin raises a database or value error is logged and skipped. A warning the Chromium reader issues through the logging module while the plugin runs, such as a cache file it could not open or damaged data in a LevelDB file that it skipped, is written to the log with the plugin name and profile path. The reader does not log everything it skips, so no warning does not establish that a profile was read in full. No rows does not establish that the site was not used.',
        'paths': ('*/Default/Web Data', '*/app_*/Default/History', '*/app_*/Default/Local Storage/leveldb/CURRENT',
                  '*/app_*/Default/Session Storage/CURRENT', '*/app_*/Default/IndexedDB/*/CURRENT',
                  '*/app_*/Default/shared_proto_db/CURRENT'),
        'output_types': ['html', 'lava', 'tsv'],
        'artifact_icon': 'globe',
    },
    'coinbase_balances_msl_plugin': {
        'name': 'Browser Data - Coinbase Balances (Mister Skinnylegs)',
        'description': 'Recovers Coinbase Balances records from the Cache',
        'author': 'Mister Skinnylegs Contributors',
        'creation_date': '2026-07-16',
        'last_update_date': '2026-12-17',
        'requirements': 'mister_skinnylegs @ git+https://github.com/cclgroupltd/mister-skinnylegs.git@482e7b37c6f8ac4fcf44e4046d00c9e4571f304f',
        'category': 'MSL Web Artifacts',
        'notes': 'The named mister-skinnylegs plugin is run once for each matched Chromium profile folder. A folder named Default is matched when it holds a Web Data file, or when it lies anywhere below a folder whose name starts with app_ (such as app_webview) and holds a History file or the CURRENT file of a Local Storage, Session Storage, IndexedDB or shared_proto_db LevelDB folder. Where an extraction holds the same profile folder under more than one storage path, only the copy under the path this module ranks first (data/data before data/user/0 and data_mirror) is read, and a store present only under another path is not read. A Chromium profile under any other folder name is not read. Where a description names the cache, that is the cache folder this module locates from the profile path: cache/Cache/Cache_Data or cache/Cache under the package folder for a profile below app_chrome, and cache/WebView/Default/HTTP Cache/Cache_Data or cache/WebView/Default/HTTP Cache for a profile below a webview or xwalk folder. For any other profile location no cache folder is searched for. When no cache folder is located the plugin is given none, and the Chromium reader then reads Cache/Cache_Data inside the profile folder if that folder is in the staged copy (this module does not request it); what each plugin returns in that case was not established here. A profile for which the plugin raises a database or value error is logged and skipped. A warning the Chromium reader issues through the logging module while the plugin runs, such as a cache file it could not open or damaged data in a LevelDB file that it skipped, is written to the log with the plugin name and profile path. The reader does not log everything it skips, so no warning does not establish that a profile was read in full. No rows does not establish that the site was not used.',
        'paths': ('*/Default/Web Data', '*/app_*/Default/History', '*/app_*/Default/Local Storage/leveldb/CURRENT',
                  '*/app_*/Default/Session Storage/CURRENT', '*/app_*/Default/IndexedDB/*/CURRENT',
                  '*/app_*/Default/shared_proto_db/CURRENT'),
        'output_types': ['html', 'lava', 'tsv'],
        'artifact_icon': 'globe',
    },
    'coinbase_transactions_msl_plugin': {
        'name': 'Browser Data - Coinbase Transactions (Mister Skinnylegs)',
        'description': 'Recovers Coinbase Transactions from the Cache',
        'author': 'Mister Skinnylegs Contributors',
        'creation_date': '2026-07-16',
        'last_update_date': '2026-12-17',
        'requirements': 'mister_skinnylegs @ git+https://github.com/cclgroupltd/mister-skinnylegs.git@482e7b37c6f8ac4fcf44e4046d00c9e4571f304f',
        'category': 'MSL Web Artifacts',
        'notes': 'The named mister-skinnylegs plugin is run once for each matched Chromium profile folder. A folder named Default is matched when it holds a Web Data file, or when it lies anywhere below a folder whose name starts with app_ (such as app_webview) and holds a History file or the CURRENT file of a Local Storage, Session Storage, IndexedDB or shared_proto_db LevelDB folder. Where an extraction holds the same profile folder under more than one storage path, only the copy under the path this module ranks first (data/data before data/user/0 and data_mirror) is read, and a store present only under another path is not read. A Chromium profile under any other folder name is not read. Where a description names the cache, that is the cache folder this module locates from the profile path: cache/Cache/Cache_Data or cache/Cache under the package folder for a profile below app_chrome, and cache/WebView/Default/HTTP Cache/Cache_Data or cache/WebView/Default/HTTP Cache for a profile below a webview or xwalk folder. For any other profile location no cache folder is searched for. When no cache folder is located the plugin is given none, and the Chromium reader then reads Cache/Cache_Data inside the profile folder if that folder is in the staged copy (this module does not request it); what each plugin returns in that case was not established here. A profile for which the plugin raises a database or value error is logged and skipped. A warning the Chromium reader issues through the logging module while the plugin runs, such as a cache file it could not open or damaged data in a LevelDB file that it skipped, is written to the log with the plugin name and profile path. The reader does not log everything it skips, so no warning does not establish that a profile was read in full. No rows does not establish that the site was not used.',
        'paths': ('*/Default/Web Data', '*/app_*/Default/History', '*/app_*/Default/Local Storage/leveldb/CURRENT',
                  '*/app_*/Default/Session Storage/CURRENT', '*/app_*/Default/IndexedDB/*/CURRENT',
                  '*/app_*/Default/shared_proto_db/CURRENT'),
        'output_types': ['html', 'lava', 'tsv'],
        'artifact_icon': 'globe',
    },
    'deepseek_user_information_msl_plugin': {
        'name': 'Browser Data - DeepSeek User Information (Mister Skinnylegs)',
        'description': 'Recovers DeepSeek user information from Cache',
        'author': 'Mister Skinnylegs Contributors',
        'creation_date': '2026-07-16',
        'last_update_date': '2026-12-17',
        'requirements': 'mister_skinnylegs @ git+https://github.com/cclgroupltd/mister-skinnylegs.git@482e7b37c6f8ac4fcf44e4046d00c9e4571f304f',
        'category': 'MSL Web Artifacts',
        'notes': 'The named mister-skinnylegs plugin is run once for each matched Chromium profile folder. A folder named Default is matched when it holds a Web Data file, or when it lies anywhere below a folder whose name starts with app_ (such as app_webview) and holds a History file or the CURRENT file of a Local Storage, Session Storage, IndexedDB or shared_proto_db LevelDB folder. Where an extraction holds the same profile folder under more than one storage path, only the copy under the path this module ranks first (data/data before data/user/0 and data_mirror) is read, and a store present only under another path is not read. A Chromium profile under any other folder name is not read. Where a description names the cache, that is the cache folder this module locates from the profile path: cache/Cache/Cache_Data or cache/Cache under the package folder for a profile below app_chrome, and cache/WebView/Default/HTTP Cache/Cache_Data or cache/WebView/Default/HTTP Cache for a profile below a webview or xwalk folder. For any other profile location no cache folder is searched for. When no cache folder is located the plugin is given none, and the Chromium reader then reads Cache/Cache_Data inside the profile folder if that folder is in the staged copy (this module does not request it); what each plugin returns in that case was not established here. A profile for which the plugin raises a database or value error is logged and skipped. A warning the Chromium reader issues through the logging module while the plugin runs, such as a cache file it could not open or damaged data in a LevelDB file that it skipped, is written to the log with the plugin name and profile path. The reader does not log everything it skips, so no warning does not establish that a profile was read in full. No rows does not establish that the site was not used.',
        'paths': ('*/Default/Web Data', '*/app_*/Default/History', '*/app_*/Default/Local Storage/leveldb/CURRENT',
                  '*/app_*/Default/Session Storage/CURRENT', '*/app_*/Default/IndexedDB/*/CURRENT',
                  '*/app_*/Default/shared_proto_db/CURRENT'),
        'output_types': ['html', 'lava', 'tsv'],
        'artifact_icon': 'globe',
    },
    'deepseek_chat_session_information_msl_plugin': {
        'name': 'Browser Data - DeepSeek Chat Session Information (Mister Skinnylegs)',
        'description': 'Recovers DeepSeek Chat Session Information from Cache and History',
        'author': 'Mister Skinnylegs Contributors',
        'creation_date': '2026-07-16',
        'last_update_date': '2026-12-17',
        'requirements': 'mister_skinnylegs @ git+https://github.com/cclgroupltd/mister-skinnylegs.git@482e7b37c6f8ac4fcf44e4046d00c9e4571f304f',
        'category': 'MSL Web Artifacts',
        'notes': 'The named mister-skinnylegs plugin is run once for each matched Chromium profile folder. A folder named Default is matched when it holds a Web Data file, or when it lies anywhere below a folder whose name starts with app_ (such as app_webview) and holds a History file or the CURRENT file of a Local Storage, Session Storage, IndexedDB or shared_proto_db LevelDB folder. Where an extraction holds the same profile folder under more than one storage path, only the copy under the path this module ranks first (data/data before data/user/0 and data_mirror) is read, and a store present only under another path is not read. A Chromium profile under any other folder name is not read. Where a description names the cache, that is the cache folder this module locates from the profile path: cache/Cache/Cache_Data or cache/Cache under the package folder for a profile below app_chrome, and cache/WebView/Default/HTTP Cache/Cache_Data or cache/WebView/Default/HTTP Cache for a profile below a webview or xwalk folder. For any other profile location no cache folder is searched for. When no cache folder is located the plugin is given none, and the Chromium reader then reads Cache/Cache_Data inside the profile folder if that folder is in the staged copy (this module does not request it); what each plugin returns in that case was not established here. A profile for which the plugin raises a database or value error is logged and skipped. A warning the Chromium reader issues through the logging module while the plugin runs, such as a cache file it could not open or damaged data in a LevelDB file that it skipped, is written to the log with the plugin name and profile path. The reader does not log everything it skips, so no warning does not establish that a profile was read in full. No rows does not establish that the site was not used. The History Timestamp column is a History visit time; on a row from the cache it is empty (the plugin gives N/A there). Chromium stores the History visit time as a count from 1601-01-01 00:00:00 UTC (https://github.com/chromium/chromium/blob/49d8f5e58b78cc88a965952b2f242decd4347200/base/time/time.h#L5-L7), in microseconds (https://github.com/chromium/chromium/blob/49d8f5e58b78cc88a965952b2f242decd4347200/components/history/core/browser/visit_database.cc#L276, https://github.com/chromium/chromium/blob/49d8f5e58b78cc88a965952b2f242decd4347200/sql/statement.cc#L555-L561). The pinned Chromium reader (ccl_chromium_reader 9e02ddf7, requirements-msl-lock.txt) decodes them into a time with no zone, and this module reports it as UTC. A time of exactly 1601-01-01 00:00:00, which the reader gives for a stored 0, is left empty. LAVA holds these times to the whole second; the TSV and HTML reports keep the fraction. The typed time columns are placed first. Chat Created Time and Chat Updated Time are not typed as times: the plugin converts them with the time zone of the machine running the analysis (https://github.com/cclgroupltd/mister-skinnylegs/blob/v0.0.18/mister_skinnylegs/plugins/deepseek_plugin.py#L81-L86); on a row from History the plugin gives the text Unknown.',
        'paths': ('*/Default/Web Data', '*/app_*/Default/History', '*/app_*/Default/Local Storage/leveldb/CURRENT',
                  '*/app_*/Default/Session Storage/CURRENT', '*/app_*/Default/IndexedDB/*/CURRENT',
                  '*/app_*/Default/shared_proto_db/CURRENT'),
        'output_types': ['html', 'lava', 'tsv'],
        'artifact_icon': 'globe',
    },
    'deepseek_chat_messages_msl_plugin': {
        'name': 'Browser Data - DeepSeek Chat Messages (Mister Skinnylegs)',
        'description': 'Recovers DeepSeek Chat Messages from Cache',
        'author': 'Mister Skinnylegs Contributors',
        'creation_date': '2026-07-16',
        'last_update_date': '2026-12-17',
        'requirements': 'mister_skinnylegs @ git+https://github.com/cclgroupltd/mister-skinnylegs.git@482e7b37c6f8ac4fcf44e4046d00c9e4571f304f',
        'category': 'MSL Web Artifacts',
        'notes': 'The named mister-skinnylegs plugin is run once for each matched Chromium profile folder. A folder named Default is matched when it holds a Web Data file, or when it lies anywhere below a folder whose name starts with app_ (such as app_webview) and holds a History file or the CURRENT file of a Local Storage, Session Storage, IndexedDB or shared_proto_db LevelDB folder. Where an extraction holds the same profile folder under more than one storage path, only the copy under the path this module ranks first (data/data before data/user/0 and data_mirror) is read, and a store present only under another path is not read. A Chromium profile under any other folder name is not read. Where a description names the cache, that is the cache folder this module locates from the profile path: cache/Cache/Cache_Data or cache/Cache under the package folder for a profile below app_chrome, and cache/WebView/Default/HTTP Cache/Cache_Data or cache/WebView/Default/HTTP Cache for a profile below a webview or xwalk folder. For any other profile location no cache folder is searched for. When no cache folder is located the plugin is given none, and the Chromium reader then reads Cache/Cache_Data inside the profile folder if that folder is in the staged copy (this module does not request it); what each plugin returns in that case was not established here. A profile for which the plugin raises a database or value error is logged and skipped. A warning the Chromium reader issues through the logging module while the plugin runs, such as a cache file it could not open or damaged data in a LevelDB file that it skipped, is written to the log with the plugin name and profile path. The reader does not log everything it skips, so no warning does not establish that a profile was read in full. No rows does not establish that the site was not used.',
        'paths': ('*/Default/Web Data', '*/app_*/Default/History', '*/app_*/Default/Local Storage/leveldb/CURRENT',
                  '*/app_*/Default/Session Storage/CURRENT', '*/app_*/Default/IndexedDB/*/CURRENT',
                  '*/app_*/Default/shared_proto_db/CURRENT'),
        'output_types': ['html', 'lava', 'tsv'],
        'artifact_icon': 'globe',
    },
    'discord_chat_messages_msl_plugin': {
        'name': 'Browser Data - Discord Chat Messages (Mister Skinnylegs)',
        'description': 'Recovers Discord chat messages from the Cache',
        'author': 'Mister Skinnylegs Contributors',
        'creation_date': '2026-07-16',
        'last_update_date': '2026-12-17',
        'requirements': 'mister_skinnylegs @ git+https://github.com/cclgroupltd/mister-skinnylegs.git@482e7b37c6f8ac4fcf44e4046d00c9e4571f304f',
        'category': 'MSL Web Artifacts',
        'notes': 'The named mister-skinnylegs plugin is run once for each matched Chromium profile folder. A folder named Default is matched when it holds a Web Data file, or when it lies anywhere below a folder whose name starts with app_ (such as app_webview) and holds a History file or the CURRENT file of a Local Storage, Session Storage, IndexedDB or shared_proto_db LevelDB folder. Where an extraction holds the same profile folder under more than one storage path, only the copy under the path this module ranks first (data/data before data/user/0 and data_mirror) is read, and a store present only under another path is not read. A Chromium profile under any other folder name is not read. Where a description names the cache, that is the cache folder this module locates from the profile path: cache/Cache/Cache_Data or cache/Cache under the package folder for a profile below app_chrome, and cache/WebView/Default/HTTP Cache/Cache_Data or cache/WebView/Default/HTTP Cache for a profile below a webview or xwalk folder. For any other profile location no cache folder is searched for. When no cache folder is located the plugin is given none, and the Chromium reader then reads Cache/Cache_Data inside the profile folder if that folder is in the staged copy (this module does not request it); what each plugin returns in that case was not established here. A profile for which the plugin raises a database or value error is logged and skipped. A warning the Chromium reader issues through the logging module while the plugin runs, such as a cache file it could not open or damaged data in a LevelDB file that it skipped, is written to the log with the plugin name and profile path. The reader does not log everything it skips, so no warning does not establish that a profile was read in full. No rows does not establish that the site was not used.',
        'paths': ('*/Default/Web Data', '*/app_*/Default/History', '*/app_*/Default/Local Storage/leveldb/CURRENT',
                  '*/app_*/Default/Session Storage/CURRENT', '*/app_*/Default/IndexedDB/*/CURRENT',
                  '*/app_*/Default/shared_proto_db/CURRENT'),
        'output_types': ['html', 'lava', 'tsv'],
        'artifact_icon': 'globe',
    },
    'dropbox_session_storage_user_activity_msl_plugin': {
        'name': 'Browser Data - Dropbox Session Storage User Activity (Mister Skinnylegs)',
        'description': "Reports the Dropbox 'uxa' records held in Session Storage (last active time, visit id, previous URL and clicked link values as the site stored them)",
        'author': 'Mister Skinnylegs Contributors',
        'creation_date': '2026-07-16',
        'last_update_date': '2026-12-17',
        'requirements': 'mister_skinnylegs @ git+https://github.com/cclgroupltd/mister-skinnylegs.git@482e7b37c6f8ac4fcf44e4046d00c9e4571f304f',
        'category': 'MSL Web Artifacts',
        'notes': 'The named mister-skinnylegs plugin is run once for each matched Chromium profile folder. A folder named Default is matched when it holds a Web Data file, or when it lies anywhere below a folder whose name starts with app_ (such as app_webview) and holds a History file or the CURRENT file of a Local Storage, Session Storage, IndexedDB or shared_proto_db LevelDB folder. Where an extraction holds the same profile folder under more than one storage path, only the copy under the path this module ranks first (data/data before data/user/0 and data_mirror) is read, and a store present only under another path is not read. A Chromium profile under any other folder name is not read. Where a description names the cache, that is the cache folder this module locates from the profile path: cache/Cache/Cache_Data or cache/Cache under the package folder for a profile below app_chrome, and cache/WebView/Default/HTTP Cache/Cache_Data or cache/WebView/Default/HTTP Cache for a profile below a webview or xwalk folder. For any other profile location no cache folder is searched for. When no cache folder is located the plugin is given none, and the Chromium reader then reads Cache/Cache_Data inside the profile folder if that folder is in the staged copy (this module does not request it); what each plugin returns in that case was not established here. A profile for which the plugin raises a database or value error is logged and skipped. A warning the Chromium reader issues through the logging module while the plugin runs, such as a cache file it could not open or damaged data in a LevelDB file that it skipped, is written to the log with the plugin name and profile path. The reader does not log everything it skips, so no warning does not establish that a profile was read in full. No rows does not establish that the site was not used.',
        'paths': ('*/Default/Web Data', '*/app_*/Default/History', '*/app_*/Default/Local Storage/leveldb/CURRENT',
                  '*/app_*/Default/Session Storage/CURRENT', '*/app_*/Default/IndexedDB/*/CURRENT',
                  '*/app_*/Default/shared_proto_db/CURRENT'),
        'output_types': ['html', 'lava', 'tsv'],
        'artifact_icon': 'globe',
    },
    'dropbox_file_system_msl_plugin': {
        'name': 'Browser Data - Dropbox File System (Mister Skinnylegs)',
        'description': 'Recovers a partial file system from URLs in the history',
        'author': 'Mister Skinnylegs Contributors',
        'creation_date': '2026-07-16',
        'last_update_date': '2026-12-17',
        'requirements': 'mister_skinnylegs @ git+https://github.com/cclgroupltd/mister-skinnylegs.git@482e7b37c6f8ac4fcf44e4046d00c9e4571f304f',
        'category': 'MSL Web Artifacts',
        'notes': 'The named mister-skinnylegs plugin is run once for each matched Chromium profile folder. A folder named Default is matched when it holds a Web Data file, or when it lies anywhere below a folder whose name starts with app_ (such as app_webview) and holds a History file or the CURRENT file of a Local Storage, Session Storage, IndexedDB or shared_proto_db LevelDB folder. Where an extraction holds the same profile folder under more than one storage path, only the copy under the path this module ranks first (data/data before data/user/0 and data_mirror) is read, and a store present only under another path is not read. A Chromium profile under any other folder name is not read. Where a description names the cache, that is the cache folder this module locates from the profile path: cache/Cache/Cache_Data or cache/Cache under the package folder for a profile below app_chrome, and cache/WebView/Default/HTTP Cache/Cache_Data or cache/WebView/Default/HTTP Cache for a profile below a webview or xwalk folder. For any other profile location no cache folder is searched for. When no cache folder is located the plugin is given none, and the Chromium reader then reads Cache/Cache_Data inside the profile folder if that folder is in the staged copy (this module does not request it); what each plugin returns in that case was not established here. A profile for which the plugin raises a database or value error is logged and skipped. A warning the Chromium reader issues through the logging module while the plugin runs, such as a cache file it could not open or damaged data in a LevelDB file that it skipped, is written to the log with the plugin name and profile path. The reader does not log everything it skips, so no warning does not establish that a profile was read in full. No rows does not establish that the site was not used.',
        'paths': ('*/Default/Web Data', '*/app_*/Default/History', '*/app_*/Default/Local Storage/leveldb/CURRENT',
                  '*/app_*/Default/Session Storage/CURRENT', '*/app_*/Default/IndexedDB/*/CURRENT',
                  '*/app_*/Default/shared_proto_db/CURRENT'),
        'output_types': ['html', 'lava', 'tsv'],
        'artifact_icon': 'globe',
    },
    'dropbox_thumbnails_msl_plugin': {
        'name': 'Browser Data - Dropbox Thumbnails (Mister Skinnylegs)',
        'description': 'Recovers thumbnails for files stored in Dropbox',
        'author': 'Mister Skinnylegs Contributors',
        'creation_date': '2026-07-16',
        'last_update_date': '2026-12-17',
        'requirements': 'mister_skinnylegs @ git+https://github.com/cclgroupltd/mister-skinnylegs.git@482e7b37c6f8ac4fcf44e4046d00c9e4571f304f',
        'category': 'MSL Web Artifacts',
        'notes': 'The named mister-skinnylegs plugin is run once for each matched Chromium profile folder. A folder named Default is matched when it holds a Web Data file, or when it lies anywhere below a folder whose name starts with app_ (such as app_webview) and holds a History file or the CURRENT file of a Local Storage, Session Storage, IndexedDB or shared_proto_db LevelDB folder. Where an extraction holds the same profile folder under more than one storage path, only the copy under the path this module ranks first (data/data before data/user/0 and data_mirror) is read, and a store present only under another path is not read. A Chromium profile under any other folder name is not read. Where a description names the cache, that is the cache folder this module locates from the profile path: cache/Cache/Cache_Data or cache/Cache under the package folder for a profile below app_chrome, and cache/WebView/Default/HTTP Cache/Cache_Data or cache/WebView/Default/HTTP Cache for a profile below a webview or xwalk folder. For any other profile location no cache folder is searched for. When no cache folder is located the plugin is given none, and the Chromium reader then reads Cache/Cache_Data inside the profile folder if that folder is in the staged copy (this module does not request it); what each plugin returns in that case was not established here. A profile for which the plugin raises a database or value error is logged and skipped. A warning the Chromium reader issues through the logging module while the plugin runs, such as a cache file it could not open or damaged data in a LevelDB file that it skipped, is written to the log with the plugin name and profile path. The reader does not log everything it skips, so no warning does not establish that a profile was read in full. No rows does not establish that the site was not used. The cache request time and cache response time columns are cache times. Chromium stores the cache request and response times as a count from 1601-01-01 00:00:00 UTC (https://github.com/chromium/chromium/blob/49d8f5e58b78cc88a965952b2f242decd4347200/base/time/time.h#L5-L7), in microseconds (https://github.com/chromium/chromium/blob/49d8f5e58b78cc88a965952b2f242decd4347200/net/http/http_response_info.cc#L526-L527). The pinned Chromium reader (ccl_chromium_reader 9e02ddf7, requirements-msl-lock.txt) decodes them into a time with no zone, and this module reports it as UTC. A time of exactly 1601-01-01 00:00:00, which the reader gives for a stored 0, is left empty. LAVA holds these times to the whole second; the TSV and HTML reports keep the fraction. The typed time columns are placed first.',
        'paths': ('*/Default/Web Data', '*/app_*/Default/History', '*/app_*/Default/Local Storage/leveldb/CURRENT',
                  '*/app_*/Default/Session Storage/CURRENT', '*/app_*/Default/IndexedDB/*/CURRENT',
                  '*/app_*/Default/shared_proto_db/CURRENT'),
        'output_types': ['html', 'lava', 'tsv'],
        'artifact_icon': 'globe',
    },
    'duckduckgo_searches_msl_plugin': {
        'name': 'Browser Data - Duckduckgo searches (Mister Skinnylegs)',
        'description': 'Recovers Duckduckgo searches from URLs in history, cache',
        'author': 'Mister Skinnylegs Contributors',
        'creation_date': '2026-07-16',
        'last_update_date': '2026-12-17',
        'requirements': 'mister_skinnylegs @ git+https://github.com/cclgroupltd/mister-skinnylegs.git@482e7b37c6f8ac4fcf44e4046d00c9e4571f304f',
        'category': 'MSL Web Artifacts',
        'notes': 'The named mister-skinnylegs plugin is run once for each matched Chromium profile folder. A folder named Default is matched when it holds a Web Data file, or when it lies anywhere below a folder whose name starts with app_ (such as app_webview) and holds a History file or the CURRENT file of a Local Storage, Session Storage, IndexedDB or shared_proto_db LevelDB folder. Where an extraction holds the same profile folder under more than one storage path, only the copy under the path this module ranks first (data/data before data/user/0 and data_mirror) is read, and a store present only under another path is not read. A Chromium profile under any other folder name is not read. Where a description names the cache, that is the cache folder this module locates from the profile path: cache/Cache/Cache_Data or cache/Cache under the package folder for a profile below app_chrome, and cache/WebView/Default/HTTP Cache/Cache_Data or cache/WebView/Default/HTTP Cache for a profile below a webview or xwalk folder. For any other profile location no cache folder is searched for. When no cache folder is located the plugin is given none, and the Chromium reader then reads Cache/Cache_Data inside the profile folder if that folder is in the staged copy (this module does not request it); what each plugin returns in that case was not established here. A profile for which the plugin raises a database or value error is logged and skipped. A warning the Chromium reader issues through the logging module while the plugin runs, such as a cache file it could not open or damaged data in a LevelDB file that it skipped, is written to the log with the plugin name and profile path. The reader does not log everything it skips, so no warning does not establish that a profile was read in full. No rows does not establish that the site was not used. The timestamp column is a History visit time or a cache request time. Chromium stores the History visit and cache request times as a count from 1601-01-01 00:00:00 UTC (https://github.com/chromium/chromium/blob/49d8f5e58b78cc88a965952b2f242decd4347200/base/time/time.h#L5-L7), in microseconds (https://github.com/chromium/chromium/blob/49d8f5e58b78cc88a965952b2f242decd4347200/components/history/core/browser/visit_database.cc#L276, https://github.com/chromium/chromium/blob/49d8f5e58b78cc88a965952b2f242decd4347200/sql/statement.cc#L555-L561; https://github.com/chromium/chromium/blob/49d8f5e58b78cc88a965952b2f242decd4347200/net/http/http_response_info.cc#L526-L527). The pinned Chromium reader (ccl_chromium_reader 9e02ddf7, requirements-msl-lock.txt) decodes them into a time with no zone, and this module reports it as UTC. A time of exactly 1601-01-01 00:00:00, which the reader gives for a stored 0, is left empty. LAVA holds these times to the whole second; the TSV and HTML reports keep the fraction. The typed time columns are placed first.',
        'paths': ('*/Default/Web Data', '*/app_*/Default/History', '*/app_*/Default/Local Storage/leveldb/CURRENT',
                  '*/app_*/Default/Session Storage/CURRENT', '*/app_*/Default/IndexedDB/*/CURRENT',
                  '*/app_*/Default/shared_proto_db/CURRENT'),
        'output_types': ['html', 'lava', 'tsv'],
        'artifact_icon': 'globe',
    },
    'google_drive_files_and_folders_msl_plugin': {
        'name': 'Browser Data - Google Drive Files and Folders (Mister Skinnylegs)',
        'description': 'Recovers Google Drive and Docs folder and file names (and urls) from history records',
        'author': 'Mister Skinnylegs Contributors',
        'creation_date': '2026-07-16',
        'last_update_date': '2026-12-17',
        'requirements': 'mister_skinnylegs @ git+https://github.com/cclgroupltd/mister-skinnylegs.git@482e7b37c6f8ac4fcf44e4046d00c9e4571f304f',
        'category': 'MSL Web Artifacts',
        'notes': 'The named mister-skinnylegs plugin is run once for each matched Chromium profile folder. A folder named Default is matched when it holds a Web Data file, or when it lies anywhere below a folder whose name starts with app_ (such as app_webview) and holds a History file or the CURRENT file of a Local Storage, Session Storage, IndexedDB or shared_proto_db LevelDB folder. Where an extraction holds the same profile folder under more than one storage path, only the copy under the path this module ranks first (data/data before data/user/0 and data_mirror) is read, and a store present only under another path is not read. A Chromium profile under any other folder name is not read. Where a description names the cache, that is the cache folder this module locates from the profile path: cache/Cache/Cache_Data or cache/Cache under the package folder for a profile below app_chrome, and cache/WebView/Default/HTTP Cache/Cache_Data or cache/WebView/Default/HTTP Cache for a profile below a webview or xwalk folder. For any other profile location no cache folder is searched for. When no cache folder is located the plugin is given none, and the Chromium reader then reads Cache/Cache_Data inside the profile folder if that folder is in the staged copy (this module does not request it); what each plugin returns in that case was not established here. A profile for which the plugin raises a database or value error is logged and skipped. A warning the Chromium reader issues through the logging module while the plugin runs, such as a cache file it could not open or damaged data in a LevelDB file that it skipped, is written to the log with the plugin name and profile path. The reader does not log everything it skips, so no warning does not establish that a profile was read in full. No rows does not establish that the site was not used. The timestamp column is a History visit time. Chromium stores the History visit time as a count from 1601-01-01 00:00:00 UTC (https://github.com/chromium/chromium/blob/49d8f5e58b78cc88a965952b2f242decd4347200/base/time/time.h#L5-L7), in microseconds (https://github.com/chromium/chromium/blob/49d8f5e58b78cc88a965952b2f242decd4347200/components/history/core/browser/visit_database.cc#L276, https://github.com/chromium/chromium/blob/49d8f5e58b78cc88a965952b2f242decd4347200/sql/statement.cc#L555-L561). The pinned Chromium reader (ccl_chromium_reader 9e02ddf7, requirements-msl-lock.txt) decodes them into a time with no zone, and this module reports it as UTC. A time of exactly 1601-01-01 00:00:00, which the reader gives for a stored 0, is left empty. LAVA holds these times to the whole second; the TSV and HTML reports keep the fraction. The typed time columns are placed first.',
        'paths': ('*/Default/Web Data', '*/app_*/Default/History', '*/app_*/Default/Local Storage/leveldb/CURRENT',
                  '*/app_*/Default/Session Storage/CURRENT', '*/app_*/Default/IndexedDB/*/CURRENT',
                  '*/app_*/Default/shared_proto_db/CURRENT'),
        'output_types': ['html', 'lava', 'tsv'],
        'artifact_icon': 'globe',
    },
    'google_drive_thumbnails_msl_plugin': {
        'name': 'Browser Data - Google Drive Thumbnails (Mister Skinnylegs)',
        'description': 'Recovers Google Drive thumbnails from the cache',
        'author': 'Mister Skinnylegs Contributors',
        'creation_date': '2026-07-16',
        'last_update_date': '2026-12-17',
        'requirements': 'mister_skinnylegs @ git+https://github.com/cclgroupltd/mister-skinnylegs.git@482e7b37c6f8ac4fcf44e4046d00c9e4571f304f',
        'category': 'MSL Web Artifacts',
        'notes': 'The named mister-skinnylegs plugin is run once for each matched Chromium profile folder. A folder named Default is matched when it holds a Web Data file, or when it lies anywhere below a folder whose name starts with app_ (such as app_webview) and holds a History file or the CURRENT file of a Local Storage, Session Storage, IndexedDB or shared_proto_db LevelDB folder. Where an extraction holds the same profile folder under more than one storage path, only the copy under the path this module ranks first (data/data before data/user/0 and data_mirror) is read, and a store present only under another path is not read. A Chromium profile under any other folder name is not read. Where a description names the cache, that is the cache folder this module locates from the profile path: cache/Cache/Cache_Data or cache/Cache under the package folder for a profile below app_chrome, and cache/WebView/Default/HTTP Cache/Cache_Data or cache/WebView/Default/HTTP Cache for a profile below a webview or xwalk folder. For any other profile location no cache folder is searched for. When no cache folder is located the plugin is given none, and the Chromium reader then reads Cache/Cache_Data inside the profile folder if that folder is in the staged copy (this module does not request it); what each plugin returns in that case was not established here. A profile for which the plugin raises a database or value error is logged and skipped. A warning the Chromium reader issues through the logging module while the plugin runs, such as a cache file it could not open or damaged data in a LevelDB file that it skipped, is written to the log with the plugin name and profile path. The reader does not log everything it skips, so no warning does not establish that a profile was read in full. No rows does not establish that the site was not used. The cache request time and cache response time columns are cache times. Chromium stores the cache request and response times as a count from 1601-01-01 00:00:00 UTC (https://github.com/chromium/chromium/blob/49d8f5e58b78cc88a965952b2f242decd4347200/base/time/time.h#L5-L7), in microseconds (https://github.com/chromium/chromium/blob/49d8f5e58b78cc88a965952b2f242decd4347200/net/http/http_response_info.cc#L526-L527). The pinned Chromium reader (ccl_chromium_reader 9e02ddf7, requirements-msl-lock.txt) decodes them into a time with no zone, and this module reports it as UTC. A time of exactly 1601-01-01 00:00:00, which the reader gives for a stored 0, is left empty. LAVA holds these times to the whole second; the TSV and HTML reports keep the fraction. The typed time columns are placed first.',
        'paths': ('*/Default/Web Data', '*/app_*/Default/History', '*/app_*/Default/Local Storage/leveldb/CURRENT',
                  '*/app_*/Default/Session Storage/CURRENT', '*/app_*/Default/IndexedDB/*/CURRENT',
                  '*/app_*/Default/shared_proto_db/CURRENT'),
        'output_types': ['html', 'lava', 'tsv'],
        'artifact_icon': 'globe',
    },
    'google_drive_usage_msl_plugin': {
        'name': 'Browser Data - Google Drive Usage (Mister Skinnylegs)',
        'description': 'Reports the ui:tabFirstStartTimeMsec Session Storage values held for drive.google.com, read as Unix milliseconds',
        'author': 'Mister Skinnylegs Contributors',
        'creation_date': '2026-07-16',
        'last_update_date': '2026-12-17',
        'requirements': 'mister_skinnylegs @ git+https://github.com/cclgroupltd/mister-skinnylegs.git@482e7b37c6f8ac4fcf44e4046d00c9e4571f304f',
        'category': 'MSL Web Artifacts',
        'notes': 'The named mister-skinnylegs plugin is run once for each matched Chromium profile folder. A folder named Default is matched when it holds a Web Data file, or when it lies anywhere below a folder whose name starts with app_ (such as app_webview) and holds a History file or the CURRENT file of a Local Storage, Session Storage, IndexedDB or shared_proto_db LevelDB folder. Where an extraction holds the same profile folder under more than one storage path, only the copy under the path this module ranks first (data/data before data/user/0 and data_mirror) is read, and a store present only under another path is not read. A Chromium profile under any other folder name is not read. Where a description names the cache, that is the cache folder this module locates from the profile path: cache/Cache/Cache_Data or cache/Cache under the package folder for a profile below app_chrome, and cache/WebView/Default/HTTP Cache/Cache_Data or cache/WebView/Default/HTTP Cache for a profile below a webview or xwalk folder. For any other profile location no cache folder is searched for. When no cache folder is located the plugin is given none, and the Chromium reader then reads Cache/Cache_Data inside the profile folder if that folder is in the staged copy (this module does not request it); what each plugin returns in that case was not established here. A profile for which the plugin raises a database or value error is logged and skipped. A warning the Chromium reader issues through the logging module while the plugin runs, such as a cache file it could not open or damaged data in a LevelDB file that it skipped, is written to the log with the plugin name and profile path. The reader does not log everything it skips, so no warning does not establish that a profile was read in full. No rows does not establish that the site was not used.',
        'paths': ('*/Default/Web Data', '*/app_*/Default/History', '*/app_*/Default/Local Storage/leveldb/CURRENT',
                  '*/app_*/Default/Session Storage/CURRENT', '*/app_*/Default/IndexedDB/*/CURRENT',
                  '*/app_*/Default/shared_proto_db/CURRENT'),
        'output_types': ['html', 'lava', 'tsv'],
        'artifact_icon': 'globe',
    },
    'google_searches_msl_plugin': {
        'name': 'Browser Data - Google searches (Mister Skinnylegs)',
        'description': 'Recovers google searches from URLs in history, session storage, cache',
        'author': 'Mister Skinnylegs Contributors',
        'creation_date': '2026-07-16',
        'last_update_date': '2026-12-17',
        'requirements': 'mister_skinnylegs @ git+https://github.com/cclgroupltd/mister-skinnylegs.git@482e7b37c6f8ac4fcf44e4046d00c9e4571f304f',
        'category': 'MSL Web Artifacts',
        'notes': 'The named mister-skinnylegs plugin is run once for each matched Chromium profile folder. A folder named Default is matched when it holds a Web Data file, or when it lies anywhere below a folder whose name starts with app_ (such as app_webview) and holds a History file or the CURRENT file of a Local Storage, Session Storage, IndexedDB or shared_proto_db LevelDB folder. Where an extraction holds the same profile folder under more than one storage path, only the copy under the path this module ranks first (data/data before data/user/0 and data_mirror) is read, and a store present only under another path is not read. A Chromium profile under any other folder name is not read. Where a description names the cache, that is the cache folder this module locates from the profile path: cache/Cache/Cache_Data or cache/Cache under the package folder for a profile below app_chrome, and cache/WebView/Default/HTTP Cache/Cache_Data or cache/WebView/Default/HTTP Cache for a profile below a webview or xwalk folder. For any other profile location no cache folder is searched for. When no cache folder is located the plugin is given none, and the Chromium reader then reads Cache/Cache_Data inside the profile folder if that folder is in the staged copy (this module does not request it); what each plugin returns in that case was not established here. A profile for which the plugin raises a database or value error is logged and skipped. A warning the Chromium reader issues through the logging module while the plugin runs, such as a cache file it could not open or damaged data in a LevelDB file that it skipped, is written to the log with the plugin name and profile path. The reader does not log everything it skips, so no warning does not establish that a profile was read in full. No rows does not establish that the site was not used. The timestamp column is a History visit time, a cache request time or, for a row from Session Storage, the milliseconds in the record key, which the plugin reads as Unix time (https://github.com/cclgroupltd/mister-skinnylegs/blob/482e7b37c6f8ac4fcf44e4046d00c9e4571f304f/mister_skinnylegs/plugins/google_plugin.py#L258). On anne_a15, 7 of the 8 Session Storage times fell within 0.6 seconds of a History or cache row for the same search term and the eighth within 10 minutes. The ei session start timestamp is the first four bytes of the URL\'s ei parameter after base64url decoding, read by the plugin as a little-endian count of Unix seconds (https://github.com/cclgroupltd/mister-skinnylegs/blob/482e7b37c6f8ac4fcf44e4046d00c9e4571f304f/mister_skinnylegs/plugins/google_plugin.py#L122-L135); on anne_a15 and dragna_pixel9a_a16 it was 8 seconds to under 19 hours earlier than the row\'s own time on each of the 56 rows that had one, and empty on the other 131. The column name is the plugin\'s; it is not a finding that the time marks a session start, and what Google means by it is not established here. The plugin fills sxsrf timestamp only for a URL whose udm parameter is 50. It takes the digits after the last colon of the URL\'s sxsrf parameter and reads them as Unix milliseconds, and leaves the column empty when there is no colon, the text is not digits, or the result is before 2001-09-09 or after 2099-12-03 (https://github.com/cclgroupltd/mister-skinnylegs/blob/482e7b37c6f8ac4fcf44e4046d00c9e4571f304f/mister_skinnylegs/plugins/google_plugin.py#L138-L152, https://github.com/cclgroupltd/mister-skinnylegs/blob/482e7b37c6f8ac4fcf44e4046d00c9e4571f304f/mister_skinnylegs/plugins/google_plugin.py#L207-L208). That reading is the plugin\'s; it was not checked against a Google source or against data, and what the time marks is not established. Only 2 rows on the 13 Android images this was run on had udm 50 and both were empty, so that decoding is not exercised here. All three columns are reported as UTC. The search term column is the URL\'s q parameter and original search term (oq) its oq parameter, after URL decoding; when a parameter repeats, the first value is used. For a URL whose udm parameter is 50, which the plugin takes to be Google AI Mode, it also reports ai mode (True on those rows and empty on every other row), udm vertical code, ai mode follow-up query (mq), decoded search term (gs_lp) and (gs_lcp), gs client and sxsrf timestamp (https://github.com/cclgroupltd/mister-skinnylegs/blob/482e7b37c6f8ac4fcf44e4046d00c9e4571f304f/mister_skinnylegs/plugins/google_plugin.py#L184-L193, https://github.com/cclgroupltd/mister-skinnylegs/blob/482e7b37c6f8ac4fcf44e4046d00c9e4571f304f/mister_skinnylegs/plugins/google_plugin.py#L207-L208); on the 13 images 2 rows had udm 50 and none had mq, gs_lp, gs_lcp or a gs client, so the protobuf decoding of gs_lp and gs_lcp is not exercised here. From this mister-skinnylegs pin the plugin returns a row whether or not the URL has a q parameter: one for every History and cache URL its search pattern matches, and one for every Session Storage hsb record under a www.google host that holds a url, with no pattern test. On the 13 images 19 such rows had none of q, oq, mq, gs_lp or gs_lcp: 9 from Session Storage, 8 from the cache and 2 History visits to a consent.google.com page whose continue parameter holds a search URL. The term inside that continue URL is not reported. This module drops a row in which all five are empty, as the report carries no URL to show what it was: on the 13 images that dropped 19 rows and left the 367 rows the previous mister-skinnylegs pin gave, unchanged in every column the two share. Those figures were measured before this module read profile folders without a Web Data file; with them the same 13 images give the same 367 rows. Chromium stores the History visit and cache request times as a count from 1601-01-01 00:00:00 UTC (https://github.com/chromium/chromium/blob/49d8f5e58b78cc88a965952b2f242decd4347200/base/time/time.h#L5-L7), in microseconds (https://github.com/chromium/chromium/blob/49d8f5e58b78cc88a965952b2f242decd4347200/components/history/core/browser/visit_database.cc#L276, https://github.com/chromium/chromium/blob/49d8f5e58b78cc88a965952b2f242decd4347200/sql/statement.cc#L555-L561; https://github.com/chromium/chromium/blob/49d8f5e58b78cc88a965952b2f242decd4347200/net/http/http_response_info.cc#L526-L527). The pinned Chromium reader (ccl_chromium_reader 9e02ddf7, requirements-msl-lock.txt) decodes them into a time with no zone, and this module reports it as UTC. A time of exactly 1601-01-01 00:00:00, which the reader gives for a stored 0, is left empty. LAVA holds these times to the whole second; the TSV and HTML reports keep the fraction. The typed time columns are placed first.',
        'paths': ('*/Default/Web Data', '*/app_*/Default/History', '*/app_*/Default/Local Storage/leveldb/CURRENT',
                  '*/app_*/Default/Session Storage/CURRENT', '*/app_*/Default/IndexedDB/*/CURRENT',
                  '*/app_*/Default/shared_proto_db/CURRENT'),
        'output_types': ['html', 'lava', 'tsv'],
        'artifact_icon': 'globe',
    },
    'o365_sharepoint_recent_files_msl_plugin': {
        'name': 'Browser Data - O365-Sharepoint recent files (Mister Skinnylegs)',
        'description': 'Recovers recent files list and any thumbnails from API responses in the cache for Sharepoint and O365',
        'author': 'Mister Skinnylegs Contributors',
        'creation_date': '2026-07-16',
        'last_update_date': '2026-12-17',
        'requirements': 'mister_skinnylegs @ git+https://github.com/cclgroupltd/mister-skinnylegs.git@482e7b37c6f8ac4fcf44e4046d00c9e4571f304f',
        'category': 'MSL Web Artifacts',
        'notes': 'The named mister-skinnylegs plugin is run once for each matched Chromium profile folder. A folder named Default is matched when it holds a Web Data file, or when it lies anywhere below a folder whose name starts with app_ (such as app_webview) and holds a History file or the CURRENT file of a Local Storage, Session Storage, IndexedDB or shared_proto_db LevelDB folder. Where an extraction holds the same profile folder under more than one storage path, only the copy under the path this module ranks first (data/data before data/user/0 and data_mirror) is read, and a store present only under another path is not read. A Chromium profile under any other folder name is not read. Where a description names the cache, that is the cache folder this module locates from the profile path: cache/Cache/Cache_Data or cache/Cache under the package folder for a profile below app_chrome, and cache/WebView/Default/HTTP Cache/Cache_Data or cache/WebView/Default/HTTP Cache for a profile below a webview or xwalk folder. For any other profile location no cache folder is searched for. When no cache folder is located the plugin is given none, and the Chromium reader then reads Cache/Cache_Data inside the profile folder if that folder is in the staged copy (this module does not request it); what each plugin returns in that case was not established here. A profile for which the plugin raises a database or value error is logged and skipped. A warning the Chromium reader issues through the logging module while the plugin runs, such as a cache file it could not open or damaged data in a LevelDB file that it skipped, is written to the log with the plugin name and profile path. The reader does not log everything it skips, so no warning does not establish that a profile was read in full. No rows does not establish that the site was not used. The cache request timestamp and cache response timestamp columns are cache times. Chromium stores the cache request and response times as a count from 1601-01-01 00:00:00 UTC (https://github.com/chromium/chromium/blob/49d8f5e58b78cc88a965952b2f242decd4347200/base/time/time.h#L5-L7), in microseconds (https://github.com/chromium/chromium/blob/49d8f5e58b78cc88a965952b2f242decd4347200/net/http/http_response_info.cc#L526-L527). The pinned Chromium reader (ccl_chromium_reader 9e02ddf7, requirements-msl-lock.txt) decodes them into a time with no zone, and this module reports it as UTC. A time of exactly 1601-01-01 00:00:00, which the reader gives for a stored 0, is left empty. LAVA holds these times to the whole second; the TSV and HTML reports keep the fraction. The typed time columns are placed first. The file created time, file modified time and record modified time columns are the values in the cached response, as the plugin gives them, and are not typed as times.',
        'paths': ('*/Default/Web Data', '*/app_*/Default/History', '*/app_*/Default/Local Storage/leveldb/CURRENT',
                  '*/app_*/Default/Session Storage/CURRENT', '*/app_*/Default/IndexedDB/*/CURRENT',
                  '*/app_*/Default/shared_proto_db/CURRENT'),
        'output_types': ['html', 'lava', 'tsv'],
        'artifact_icon': 'globe',
    },
    'o365_sharepoint_user_activity_msl_plugin': {
        'name': 'Browser Data - O365-Sharepoint user activity (Mister Skinnylegs)',
        'description': 'Reports cache, history and download records whose URLs match Sharepoint and O365 document view, edit session and download patterns',
        'author': 'Mister Skinnylegs Contributors',
        'creation_date': '2026-07-16',
        'last_update_date': '2026-12-17',
        'requirements': 'mister_skinnylegs @ git+https://github.com/cclgroupltd/mister-skinnylegs.git@482e7b37c6f8ac4fcf44e4046d00c9e4571f304f',
        'category': 'MSL Web Artifacts',
        'notes': 'The named mister-skinnylegs plugin is run once for each matched Chromium profile folder. A folder named Default is matched when it holds a Web Data file, or when it lies anywhere below a folder whose name starts with app_ (such as app_webview) and holds a History file or the CURRENT file of a Local Storage, Session Storage, IndexedDB or shared_proto_db LevelDB folder. Where an extraction holds the same profile folder under more than one storage path, only the copy under the path this module ranks first (data/data before data/user/0 and data_mirror) is read, and a store present only under another path is not read. A Chromium profile under any other folder name is not read. Where a description names the cache, that is the cache folder this module locates from the profile path: cache/Cache/Cache_Data or cache/Cache under the package folder for a profile below app_chrome, and cache/WebView/Default/HTTP Cache/Cache_Data or cache/WebView/Default/HTTP Cache for a profile below a webview or xwalk folder. For any other profile location no cache folder is searched for. When no cache folder is located the plugin is given none, and the Chromium reader then reads Cache/Cache_Data inside the profile folder if that folder is in the staged copy (this module does not request it); what each plugin returns in that case was not established here. A profile for which the plugin raises a database or value error is logged and skipped. A warning the Chromium reader issues through the logging module while the plugin runs, such as a cache file it could not open or damaged data in a LevelDB file that it skipped, is written to the log with the plugin name and profile path. The reader does not log everything it skips, so no warning does not establish that a profile was read in full. No rows does not establish that the site was not used. The timestamp column is a cache request time, a History visit time or a download start time. The cache request timestamp and cache response timestamp columns are cache times, and download_start_timestamp and download_end_timestamp are download times. Chromium stores these as a count from 1601-01-01 00:00:00 UTC (https://github.com/chromium/chromium/blob/49d8f5e58b78cc88a965952b2f242decd4347200/base/time/time.h#L5-L7): History visits and cache times in microseconds (https://github.com/chromium/chromium/blob/49d8f5e58b78cc88a965952b2f242decd4347200/components/history/core/browser/visit_database.cc#L276, https://github.com/chromium/chromium/blob/49d8f5e58b78cc88a965952b2f242decd4347200/sql/statement.cc#L555-L561; https://github.com/chromium/chromium/blob/49d8f5e58b78cc88a965952b2f242decd4347200/net/http/http_response_info.cc#L526-L527). Download times in the History database are in microseconds (https://github.com/chromium/chromium/blob/49d8f5e58b78cc88a965952b2f242decd4347200/components/history/core/browser/download_database.cc#L689), and in the shared_proto_db downloads database in milliseconds (https://github.com/chromium/chromium/blob/49d8f5e58b78cc88a965952b2f242decd4347200/components/download/database/download_db_conversions.cc#L20-L21). The pinned Chromium reader (ccl_chromium_reader 9e02ddf7, requirements-msl-lock.txt) decodes them into a time with no zone, and this module reports it as UTC. A time of exactly 1601-01-01 00:00:00 is left empty. The reader gives it for a stored 0, and for the -1 that Chromium writes to shared_proto_db when a download time is not set (https://github.com/chromium/chromium/blob/49d8f5e58b78cc88a965952b2f242decd4347200/components/download/database/download_db_conversions.cc#L198-L204). LAVA holds these times to the whole second; the TSV and HTML reports keep the fraction. The typed time columns are placed first.',
        'paths': ('*/Default/Web Data', '*/app_*/Default/History', '*/app_*/Default/Local Storage/leveldb/CURRENT',
                  '*/app_*/Default/Session Storage/CURRENT', '*/app_*/Default/IndexedDB/*/CURRENT',
                  '*/app_*/Default/shared_proto_db/CURRENT'),
        'output_types': ['html', 'lava', 'tsv'],
        'artifact_icon': 'globe',
    },
    'reddit_chat_messages_msl_plugin': {
        'name': 'Browser Data - Reddit Chat Messages (Mister Skinnylegs)',
        'description': 'Recovers Reddit chat messages from the Cache and IndexedDB',
        'author': 'Mister Skinnylegs Contributors',
        'creation_date': '2026-07-16',
        'last_update_date': '2026-12-17',
        'requirements': 'mister_skinnylegs @ git+https://github.com/cclgroupltd/mister-skinnylegs.git@482e7b37c6f8ac4fcf44e4046d00c9e4571f304f',
        'category': 'MSL Web Artifacts',
        'notes': 'The named mister-skinnylegs plugin is run once for each matched Chromium profile folder. A folder named Default is matched when it holds a Web Data file, or when it lies anywhere below a folder whose name starts with app_ (such as app_webview) and holds a History file or the CURRENT file of a Local Storage, Session Storage, IndexedDB or shared_proto_db LevelDB folder. Where an extraction holds the same profile folder under more than one storage path, only the copy under the path this module ranks first (data/data before data/user/0 and data_mirror) is read, and a store present only under another path is not read. A Chromium profile under any other folder name is not read. Where a description names the cache, that is the cache folder this module locates from the profile path: cache/Cache/Cache_Data or cache/Cache under the package folder for a profile below app_chrome, and cache/WebView/Default/HTTP Cache/Cache_Data or cache/WebView/Default/HTTP Cache for a profile below a webview or xwalk folder. For any other profile location no cache folder is searched for. When no cache folder is located the plugin is given none, and the Chromium reader then reads Cache/Cache_Data inside the profile folder if that folder is in the staged copy (this module does not request it); what each plugin returns in that case was not established here. A profile for which the plugin raises a database or value error is logged and skipped. A warning the Chromium reader issues through the logging module while the plugin runs, such as a cache file it could not open or damaged data in a LevelDB file that it skipped, is written to the log with the plugin name and profile path. The reader does not log everything it skips, so no warning does not establish that a profile was read in full. No rows does not establish that the site was not used. The timestamp utc column is the Matrix event\'s origin_server_ts, which the Matrix client-server specification defines as milliseconds since the Unix epoch (https://spec.matrix.org/v1.16/client-server-api/); the plugin decodes it into a time with no zone (https://github.com/cclgroupltd/mister-skinnylegs/blob/v0.0.18/mister_skinnylegs/plugins/reddit_plugin.py#L34-L35) and this module reports it as UTC. No Reddit row was produced on the tested images, so the unit was not checked against data. LAVA holds these times to the whole second; the TSV and HTML reports keep the fraction. The typed time columns are placed first.',
        'paths': ('*/Default/Web Data', '*/app_*/Default/History', '*/app_*/Default/Local Storage/leveldb/CURRENT',
                  '*/app_*/Default/Session Storage/CURRENT', '*/app_*/Default/IndexedDB/*/CURRENT',
                  '*/app_*/Default/shared_proto_db/CURRENT'),
        'output_types': ['html', 'lava', 'tsv'],
        'artifact_icon': 'globe',
    },
    'history_msl_plugin': {
        'name': 'Browser Data - History (Mister Skinnylegs)',
        'description': 'Reports the History records of each matched Chromium profile folder',
        'author': 'Mister Skinnylegs Contributors',
        'creation_date': '2026-07-16',
        'last_update_date': '2026-12-17',
        'requirements': 'mister_skinnylegs @ git+https://github.com/cclgroupltd/mister-skinnylegs.git@482e7b37c6f8ac4fcf44e4046d00c9e4571f304f',
        'category': 'MSL Web Artifacts',
        'notes': 'The named mister-skinnylegs plugin is run once for each matched Chromium profile folder. A folder named Default is matched when it holds a Web Data file, or when it lies anywhere below a folder whose name starts with app_ (such as app_webview) and holds a History file or the CURRENT file of a Local Storage, Session Storage, IndexedDB or shared_proto_db LevelDB folder. Where an extraction holds the same profile folder under more than one storage path, only the copy under the path this module ranks first (data/data before data/user/0 and data_mirror) is read, and a store present only under another path is not read. A Chromium profile under any other folder name is not read. Where a description names the cache, that is the cache folder this module locates from the profile path: cache/Cache/Cache_Data or cache/Cache under the package folder for a profile below app_chrome, and cache/WebView/Default/HTTP Cache/Cache_Data or cache/WebView/Default/HTTP Cache for a profile below a webview or xwalk folder. For any other profile location no cache folder is searched for. When no cache folder is located the plugin is given none, and the Chromium reader then reads Cache/Cache_Data inside the profile folder if that folder is in the staged copy (this module does not request it); what each plugin returns in that case was not established here. A profile for which the plugin raises a database or value error is logged and skipped. A warning the Chromium reader issues through the logging module while the plugin runs, such as a cache file it could not open or damaged data in a LevelDB file that it skipped, is written to the log with the plugin name and profile path. The reader does not log everything it skips, so no warning does not establish that a profile was read in full. No rows does not establish that the site was not used. The visit time column is a History visit time. Chromium stores the History visit time as a count from 1601-01-01 00:00:00 UTC (https://github.com/chromium/chromium/blob/49d8f5e58b78cc88a965952b2f242decd4347200/base/time/time.h#L5-L7), in microseconds (https://github.com/chromium/chromium/blob/49d8f5e58b78cc88a965952b2f242decd4347200/components/history/core/browser/visit_database.cc#L276, https://github.com/chromium/chromium/blob/49d8f5e58b78cc88a965952b2f242decd4347200/sql/statement.cc#L555-L561). The pinned Chromium reader (ccl_chromium_reader 9e02ddf7, requirements-msl-lock.txt) decodes them into a time with no zone, and this module reports it as UTC. A time of exactly 1601-01-01 00:00:00, which the reader gives for a stored 0, is left empty. LAVA holds these times to the whole second; the TSV and HTML reports keep the fraction. The typed time columns are placed first.',
        'paths': ('*/Default/Web Data', '*/app_*/Default/History', '*/app_*/Default/Local Storage/leveldb/CURRENT',
                  '*/app_*/Default/Session Storage/CURRENT', '*/app_*/Default/IndexedDB/*/CURRENT',
                  '*/app_*/Default/shared_proto_db/CURRENT'),
        'output_types': ['html', 'lava', 'tsv'],
        'artifact_icon': 'globe',
    },
    'downloads_msl_plugin': {
        'name': 'Browser Data - Downloads (Mister Skinnylegs)',
        'description': 'Dumps Download Records',
        'author': 'Mister Skinnylegs Contributors',
        'creation_date': '2026-07-16',
        'last_update_date': '2026-12-17',
        'requirements': 'mister_skinnylegs @ git+https://github.com/cclgroupltd/mister-skinnylegs.git@482e7b37c6f8ac4fcf44e4046d00c9e4571f304f',
        'category': 'MSL Web Artifacts',
        'notes': 'The named mister-skinnylegs plugin is run once for each matched Chromium profile folder. A folder named Default is matched when it holds a Web Data file, or when it lies anywhere below a folder whose name starts with app_ (such as app_webview) and holds a History file or the CURRENT file of a Local Storage, Session Storage, IndexedDB or shared_proto_db LevelDB folder. Where an extraction holds the same profile folder under more than one storage path, only the copy under the path this module ranks first (data/data before data/user/0 and data_mirror) is read, and a store present only under another path is not read. A Chromium profile under any other folder name is not read. Where a description names the cache, that is the cache folder this module locates from the profile path: cache/Cache/Cache_Data or cache/Cache under the package folder for a profile below app_chrome, and cache/WebView/Default/HTTP Cache/Cache_Data or cache/WebView/Default/HTTP Cache for a profile below a webview or xwalk folder. For any other profile location no cache folder is searched for. When no cache folder is located the plugin is given none, and the Chromium reader then reads Cache/Cache_Data inside the profile folder if that folder is in the staged copy (this module does not request it); what each plugin returns in that case was not established here. A profile for which the plugin raises a database or value error is logged and skipped. A warning the Chromium reader issues through the logging module while the plugin runs, such as a cache file it could not open or damaged data in a LevelDB file that it skipped, is written to the log with the plugin name and profile path. The reader does not log everything it skips, so no warning does not establish that a profile was read in full. No rows does not establish that the site was not used. The plugin reads two stores: the downloads table of the History database, and the LevelDB downloads database in the shared_proto_db folder of the profile, which this module stages for each matched profile. Each row is one stored record, and the record location column names its store (an SQLite rowid or a LevelDB sequence number). LevelDB records marked deleted are not returned. A download can appear in several rows: the reader returns every live record in the LevelDB files, which can include earlier versions of the entry for a download, and the same download can also be in History. On emu_a16_chrome_cache_known_20261209 the one image saved with Download image gave four rows (three LevelDB records and one History record), and its start time matched the recorded time of the tester tapping Download image to the second, so a row count is not a count of downloads. On that image 38 of the 42 rows, and on anne_a15 37 of the 39, have a URL under optimizationguide-pa.googleapis.com/downloads. On the known-data image the tester started one download, so those rows were not started by the tester. On both images every one of those rows has an empty tab url and every other row has one. The pinned Chromium reader decodes a LevelDB download path as UTF-16 (https://github.com/cclgroupltd/ccl_chrome_indexeddb/blob/9e02ddf7492c5b98d833a40ece8b46d345be0ba6/ccl_chromium_reader/download_common.py#L61-L62), while Chromium on Android pickles it as a byte count and the bytes of the path (https://github.com/chromium/chromium/blob/49d8f5e58b78cc88a965952b2f242decd4347200/base/files/file_path.cc#L984-L992, https://github.com/chromium/chromium/blob/49d8f5e58b78cc88a965952b2f242decd4347200/base/pickle.cc#L466-L469, https://github.com/chromium/chromium/blob/49d8f5e58b78cc88a965952b2f242decd4347200/components/download/database/download_db_conversions.cc#L194-L196). The paths on both test images are plain ASCII. For LevelDB rows this module turns the string from the reader back into those bytes, drops the padding and reads them as UTF-8, and leaves the location empty if they are not UTF-8; that case was not seen on either image. If the reader cannot decode a path as UTF-16 it raises, and the profile gives no Downloads rows; the error is in the log. On the known-data image two of the three LevelDB rows for the saved image carry a location, and each equals the location in the History record exactly. The third has none. Chromium stores download times as a count from 1601-01-01 00:00:00 UTC (https://github.com/chromium/chromium/blob/49d8f5e58b78cc88a965952b2f242decd4347200/base/time/time.h#L5-L7). Download times in the History database are in microseconds (https://github.com/chromium/chromium/blob/49d8f5e58b78cc88a965952b2f242decd4347200/components/history/core/browser/download_database.cc#L689), and in the shared_proto_db downloads database in milliseconds (https://github.com/chromium/chromium/blob/49d8f5e58b78cc88a965952b2f242decd4347200/components/download/database/download_db_conversions.cc#L20-L21). The pinned Chromium reader (ccl_chromium_reader 9e02ddf7, requirements-msl-lock.txt) decodes them into a time with no zone, and this module reports it as UTC. A time of exactly 1601-01-01 00:00:00 is left empty. The reader gives it for a stored 0, and for the -1 that Chromium writes to shared_proto_db when a download time is not set (https://github.com/chromium/chromium/blob/49d8f5e58b78cc88a965952b2f242decd4347200/components/download/database/download_db_conversions.cc#L198-L204). LAVA holds these times to the whole second; the TSV and HTML reports keep the fraction. The typed time columns are placed first.',
        'paths': ('*/Default/Web Data', '*/app_*/Default/History', '*/app_*/Default/Local Storage/leveldb/CURRENT',
                  '*/app_*/Default/Session Storage/CURRENT', '*/app_*/Default/IndexedDB/*/CURRENT',
                  '*/app_*/Default/shared_proto_db/CURRENT'),
        'output_types': ['html', 'lava', 'tsv'],
        'artifact_icon': 'globe',
        'sample_data': {
            'anne_a15': 'Android 15 | 39 rows',
            'emu_a16_chrome_cache_known_20261209': 'Android 16 | 42 rows',
        },
    },
    'localstorage_msl_plugin': {
        'name': 'Browser Data - Localstorage (Mister Skinnylegs)',
        'description': 'Dumps Localstorage Records',
        'author': 'Mister Skinnylegs Contributors',
        'creation_date': '2026-07-16',
        'last_update_date': '2026-12-17',
        'requirements': 'mister_skinnylegs @ git+https://github.com/cclgroupltd/mister-skinnylegs.git@482e7b37c6f8ac4fcf44e4046d00c9e4571f304f',
        'category': 'MSL Web Artifacts',
        'notes': 'The named mister-skinnylegs plugin is run once for each matched Chromium profile folder. A folder named Default is matched when it holds a Web Data file, or when it lies anywhere below a folder whose name starts with app_ (such as app_webview) and holds a History file or the CURRENT file of a Local Storage, Session Storage, IndexedDB or shared_proto_db LevelDB folder. Where an extraction holds the same profile folder under more than one storage path, only the copy under the path this module ranks first (data/data before data/user/0 and data_mirror) is read, and a store present only under another path is not read. A Chromium profile under any other folder name is not read. Where a description names the cache, that is the cache folder this module locates from the profile path: cache/Cache/Cache_Data or cache/Cache under the package folder for a profile below app_chrome, and cache/WebView/Default/HTTP Cache/Cache_Data or cache/WebView/Default/HTTP Cache for a profile below a webview or xwalk folder. For any other profile location no cache folder is searched for. When no cache folder is located the plugin is given none, and the Chromium reader then reads Cache/Cache_Data inside the profile folder if that folder is in the staged copy (this module does not request it); what each plugin returns in that case was not established here. A profile for which the plugin raises a database or value error is logged and skipped. A warning the Chromium reader issues through the logging module while the plugin runs, such as a cache file it could not open or damaged data in a LevelDB file that it skipped, is written to the log with the plugin name and profile path. The reader does not log everything it skips, so no warning does not establish that a profile was read in full. No rows does not establish that the site was not used.',
        'paths': ('*/Default/Web Data', '*/app_*/Default/History', '*/app_*/Default/Local Storage/leveldb/CURRENT',
                  '*/app_*/Default/Session Storage/CURRENT', '*/app_*/Default/IndexedDB/*/CURRENT',
                  '*/app_*/Default/shared_proto_db/CURRENT'),
        'output_types': ['html', 'lava', 'tsv'],
        'artifact_icon': 'globe',
    },
    'sessionstorage_msl_plugin': {
        'name': 'Browser Data - Sessionstorage (Mister Skinnylegs)',
        'description': 'Dumps Sessionstorage Records',
        'author': 'Mister Skinnylegs Contributors',
        'creation_date': '2026-07-16',
        'last_update_date': '2026-12-17',
        'requirements': 'mister_skinnylegs @ git+https://github.com/cclgroupltd/mister-skinnylegs.git@482e7b37c6f8ac4fcf44e4046d00c9e4571f304f',
        'category': 'MSL Web Artifacts',
        'notes': 'The named mister-skinnylegs plugin is run once for each matched Chromium profile folder. A folder named Default is matched when it holds a Web Data file, or when it lies anywhere below a folder whose name starts with app_ (such as app_webview) and holds a History file or the CURRENT file of a Local Storage, Session Storage, IndexedDB or shared_proto_db LevelDB folder. Where an extraction holds the same profile folder under more than one storage path, only the copy under the path this module ranks first (data/data before data/user/0 and data_mirror) is read, and a store present only under another path is not read. A Chromium profile under any other folder name is not read. Where a description names the cache, that is the cache folder this module locates from the profile path: cache/Cache/Cache_Data or cache/Cache under the package folder for a profile below app_chrome, and cache/WebView/Default/HTTP Cache/Cache_Data or cache/WebView/Default/HTTP Cache for a profile below a webview or xwalk folder. For any other profile location no cache folder is searched for. When no cache folder is located the plugin is given none, and the Chromium reader then reads Cache/Cache_Data inside the profile folder if that folder is in the staged copy (this module does not request it); what each plugin returns in that case was not established here. A profile for which the plugin raises a database or value error is logged and skipped. A warning the Chromium reader issues through the logging module while the plugin runs, such as a cache file it could not open or damaged data in a LevelDB file that it skipped, is written to the log with the plugin name and profile path. The reader does not log everything it skips, so no warning does not establish that a profile was read in full. No rows does not establish that the site was not used.',
        'paths': ('*/Default/Web Data', '*/app_*/Default/History', '*/app_*/Default/Local Storage/leveldb/CURRENT',
                  '*/app_*/Default/Session Storage/CURRENT', '*/app_*/Default/IndexedDB/*/CURRENT',
                  '*/app_*/Default/shared_proto_db/CURRENT'),
        'output_types': ['html', 'lava', 'tsv'],
        'artifact_icon': 'globe',
    },
    'roblox_chat_conversations_msl_plugin': {
        'name': 'Browser Data - Roblox Chat Conversations (Mister Skinnylegs)',
        'description': 'Recovers Roblox platform chat conversations from get-user-conversations responses in the cache this module locates for the profile, plus legacy chat.roblox.com listings, which the plugin reads on a best-effort basis',
        'author': 'Mister Skinnylegs Contributors',
        'creation_date': '2026-12-17',
        'last_update_date': '2026-12-17',
        'requirements': 'mister_skinnylegs @ git+https://github.com/cclgroupltd/mister-skinnylegs.git@482e7b37c6f8ac4fcf44e4046d00c9e4571f304f',
        'category': 'MSL Web Artifacts',
        'notes': 'The named mister-skinnylegs plugin is run once for each matched Chromium profile folder. A folder named Default is matched when it holds a Web Data file, or when it lies anywhere below a folder whose name starts with app_ (such as app_webview) and holds a History file or the CURRENT file of a Local Storage, Session Storage, IndexedDB or shared_proto_db LevelDB folder. Where an extraction holds the same profile folder under more than one storage path, only the copy under the path this module ranks first (data/data before data/user/0 and data_mirror) is read, and a store present only under another path is not read. A Chromium profile under any other folder name is not read. Where a description names the cache, that is the cache folder this module locates from the profile path: cache/Cache/Cache_Data or cache/Cache under the package folder for a profile below app_chrome, and cache/WebView/Default/HTTP Cache/Cache_Data or cache/WebView/Default/HTTP Cache for a profile below a webview or xwalk folder. For any other profile location no cache folder is searched for. When no cache folder is located the plugin is given none, and the Chromium reader then reads Cache/Cache_Data inside the profile folder if that folder is in the staged copy (this module does not request it); what each plugin returns in that case was not established here. A profile for which the plugin raises a database or value error is logged and skipped. A warning the Chromium reader issues through the logging module while the plugin runs, such as a cache file it could not open or damaged data in a LevelDB file that it skipped, is written to the log with the plugin name and profile path. The reader does not log everything it skips, so no warning does not establish that a profile was read in full. No rows does not establish that the site was not used. For a platform listing the plugin keeps a conversation once per distinct updated at value (https://github.com/cclgroupltd/mister-skinnylegs/blob/482e7b37c6f8ac4fcf44e4046d00c9e4571f304f/mister_skinnylegs/plugins/roblox_plugin.py#L300-L314). Legacy listings are not collapsed: each entry in each cached legacy response is a row. Sort index (as stored) is the conversation sort_index from the response. The plugin returns it as a last activity time read as Unix milliseconds (https://github.com/cclgroupltd/mister-skinnylegs/blob/482e7b37c6f8ac4fcf44e4046d00c9e4571f304f/mister_skinnylegs/plugins/roblox_plugin.py#L80-L84, https://github.com/cclgroupltd/mister-skinnylegs/blob/482e7b37c6f8ac4fcf44e4046d00c9e4571f304f/mister_skinnylegs/plugins/roblox_plugin.py#L334); this module reports the number instead, because neither that unit nor what the value marks is established. The column is empty when sort_index is not a number and for legacy listings. Created at, updated at and latest message timestamp are the values in the cached response, as the plugin gives them, and are not typed as times. The latest message columns hold preview_message, or the first entry of messages when there is none; that this is the newest message is the reading of the plugin and is not established. For a legacy listing the plugin puts initiator.targetId in the creator id column and the hasUnreadMessages value in unread message count. Participants lists each participant id, with the display name and user name the response gives for it where it gives one (user_data in a platform listing, the participants list in a legacy one). No Roblox row was produced on any image tested, so the fields were not checked against data.',
        'paths': ('*/Default/Web Data', '*/app_*/Default/History', '*/app_*/Default/Local Storage/leveldb/CURRENT',
                  '*/app_*/Default/Session Storage/CURRENT', '*/app_*/Default/IndexedDB/*/CURRENT',
                  '*/app_*/Default/shared_proto_db/CURRENT'),
        'output_types': ['html', 'lava', 'tsv'],
        'artifact_icon': 'globe',
        'sample_data': {
            'anne_a15': 'Android 15 | 0 rows',
            'dragna_pixel9a_a16': 'Android 16 | 0 rows',
            'pixel7a_a14': 'Android 14 | 0 rows',
            's20fe_a13': 'Android 13 | 0 rows',
        },
    },
    'roblox_chat_messages_msl_plugin': {
        'name': 'Browser Data - Roblox Chat Messages (Mister Skinnylegs)',
        'description': 'Recovers Roblox platform chat messages from get-conversation-messages responses and from the messages embedded in conversation listings in the cache this module locates for the profile, plus legacy chat.roblox.com messages, which the plugin reads on a best-effort basis',
        'author': 'Mister Skinnylegs Contributors',
        'creation_date': '2026-12-17',
        'last_update_date': '2026-12-17',
        'requirements': 'mister_skinnylegs @ git+https://github.com/cclgroupltd/mister-skinnylegs.git@482e7b37c6f8ac4fcf44e4046d00c9e4571f304f',
        'category': 'MSL Web Artifacts',
        'notes': 'The named mister-skinnylegs plugin is run once for each matched Chromium profile folder. A folder named Default is matched when it holds a Web Data file, or when it lies anywhere below a folder whose name starts with app_ (such as app_webview) and holds a History file or the CURRENT file of a Local Storage, Session Storage, IndexedDB or shared_proto_db LevelDB folder. Where an extraction holds the same profile folder under more than one storage path, only the copy under the path this module ranks first (data/data before data/user/0 and data_mirror) is read, and a store present only under another path is not read. A Chromium profile under any other folder name is not read. Where a description names the cache, that is the cache folder this module locates from the profile path: cache/Cache/Cache_Data or cache/Cache under the package folder for a profile below app_chrome, and cache/WebView/Default/HTTP Cache/Cache_Data or cache/WebView/Default/HTTP Cache for a profile below a webview or xwalk folder. For any other profile location no cache folder is searched for. When no cache folder is located the plugin is given none, and the Chromium reader then reads Cache/Cache_Data inside the profile folder if that folder is in the staged copy (this module does not request it); what each plugin returns in that case was not established here. A profile for which the plugin raises a database or value error is logged and skipped. A warning the Chromium reader issues through the logging module while the plugin runs, such as a cache file it could not open or damaged data in a LevelDB file that it skipped, is written to the log with the plugin name and profile path. The reader does not log everything it skips, so no warning does not establish that a profile was read in full. No rows does not establish that the site was not used. A message found in several cached responses is reported once per conversation and message id (https://github.com/cclgroupltd/mister-skinnylegs/blob/482e7b37c6f8ac4fcf44e4046d00c9e4571f304f/mister_skinnylegs/plugins/roblox_plugin.py#L403-L414). Where a cached platform chat response cannot be read as a JSON object, the plugin tries to recover whole message objects from its text; it finds only objects in the field order it expects, and the source endpoint column then ends in (salvaged from partial file) (https://github.com/cclgroupltd/mister-skinnylegs/blob/482e7b37c6f8ac4fcf44e4046d00c9e4571f304f/mister_skinnylegs/plugins/roblox_plugin.py#L432-L449). A message salvaged from a conversation listing has no conversation id. Legacy responses are not salvaged. Sender name is looked up from the participant details in cached conversation listings and is empty when none was cached. Visibility, is deleted and moderation type are the response\'s fields, not interpreted by the plugin. The timestamp column holds the message created_at value, or the sent value when there is no created_at. These are the values in the cached response, as the plugin gives them, and are not typed as times. Message type holds the type, messageType or senderType field of the response, whichever is present first. No Roblox row was produced on any image tested, so the fields were not checked against data.',
        'paths': ('*/Default/Web Data', '*/app_*/Default/History', '*/app_*/Default/Local Storage/leveldb/CURRENT',
                  '*/app_*/Default/Session Storage/CURRENT', '*/app_*/Default/IndexedDB/*/CURRENT',
                  '*/app_*/Default/shared_proto_db/CURRENT'),
        'output_types': ['html', 'lava', 'tsv'],
        'artifact_icon': 'globe',
        'sample_data': {
            'anne_a15': 'Android 15 | 0 rows',
            'dragna_pixel9a_a16': 'Android 16 | 0 rows',
            'pixel7a_a14': 'Android 14 | 0 rows',
            's20fe_a13': 'Android 13 | 0 rows',
        },
    },
    'roblox_chat_users_msl_plugin': {
        'name': 'Browser Data - Roblox Chat Users (Mister Skinnylegs)',
        'description': 'Lists the Roblox users named in the chat conversation responses in the cache this module locates for the profile, with the conversations each one is seen in',
        'author': 'Mister Skinnylegs Contributors',
        'creation_date': '2026-12-17',
        'last_update_date': '2026-12-17',
        'requirements': 'mister_skinnylegs @ git+https://github.com/cclgroupltd/mister-skinnylegs.git@482e7b37c6f8ac4fcf44e4046d00c9e4571f304f',
        'category': 'MSL Web Artifacts',
        'notes': 'The named mister-skinnylegs plugin is run once for each matched Chromium profile folder. A folder named Default is matched when it holds a Web Data file, or when it lies anywhere below a folder whose name starts with app_ (such as app_webview) and holds a History file or the CURRENT file of a Local Storage, Session Storage, IndexedDB or shared_proto_db LevelDB folder. Where an extraction holds the same profile folder under more than one storage path, only the copy under the path this module ranks first (data/data before data/user/0 and data_mirror) is read, and a store present only under another path is not read. A Chromium profile under any other folder name is not read. Where a description names the cache, that is the cache folder this module locates from the profile path: cache/Cache/Cache_Data or cache/Cache under the package folder for a profile below app_chrome, and cache/WebView/Default/HTTP Cache/Cache_Data or cache/WebView/Default/HTTP Cache for a profile below a webview or xwalk folder. For any other profile location no cache folder is searched for. When no cache folder is located the plugin is given none, and the Chromium reader then reads Cache/Cache_Data inside the profile folder if that folder is in the staged copy (this module does not request it); what each plugin returns in that case was not established here. A profile for which the plugin raises a database or value error is logged and skipped. A warning the Chromium reader issues through the logging module while the plugin runs, such as a cache file it could not open or damaged data in a LevelDB file that it skipped, is written to the log with the plugin name and profile path. The reader does not log everything it skips, so no warning does not establish that a profile was read in full. No rows does not establish that the site was not used. Possible account owner is the plugin\'s heuristic, not a finding: it is Yes for a user present in every recovered conversation when more than one conversation was recovered, No for the other users in that case, and empty when one or no conversation was recovered (https://github.com/cclgroupltd/mister-skinnylegs/blob/482e7b37c6f8ac4fcf44e4046d00c9e4571f304f/mister_skinnylegs/plugins/roblox_plugin.py#L532-L540). Conversation ids lists at most 20 ids followed by a count of the rest. No Roblox row was produced on any image tested, so the fields were not checked against data.',
        'paths': ('*/Default/Web Data', '*/app_*/Default/History', '*/app_*/Default/Local Storage/leveldb/CURRENT',
                  '*/app_*/Default/Session Storage/CURRENT', '*/app_*/Default/IndexedDB/*/CURRENT',
                  '*/app_*/Default/shared_proto_db/CURRENT'),
        'output_types': ['html', 'lava', 'tsv'],
        'artifact_icon': 'globe',
        'sample_data': {
            'anne_a15': 'Android 15 | 0 rows',
            'dragna_pixel9a_a16': 'Android 16 | 0 rows',
            'pixel7a_a14': 'Android 14 | 0 rows',
            's20fe_a13': 'Android 13 | 0 rows',
        },
    },
    'roblox_private_messages_msl_plugin': {
        'name': 'Browser Data - Roblox Private Messages (Mister Skinnylegs)',
        'description': 'Recovers Roblox private messages from privatemessages.roblox.com message responses (folder listings and single messages) in the cache this module locates for the profile',
        'author': 'Mister Skinnylegs Contributors',
        'creation_date': '2026-12-17',
        'last_update_date': '2026-12-17',
        'requirements': 'mister_skinnylegs @ git+https://github.com/cclgroupltd/mister-skinnylegs.git@482e7b37c6f8ac4fcf44e4046d00c9e4571f304f',
        'category': 'MSL Web Artifacts',
        'notes': 'The named mister-skinnylegs plugin is run once for each matched Chromium profile folder. A folder named Default is matched when it holds a Web Data file, or when it lies anywhere below a folder whose name starts with app_ (such as app_webview) and holds a History file or the CURRENT file of a Local Storage, Session Storage, IndexedDB or shared_proto_db LevelDB folder. Where an extraction holds the same profile folder under more than one storage path, only the copy under the path this module ranks first (data/data before data/user/0 and data_mirror) is read, and a store present only under another path is not read. A Chromium profile under any other folder name is not read. Where a description names the cache, that is the cache folder this module locates from the profile path: cache/Cache/Cache_Data or cache/Cache under the package folder for a profile below app_chrome, and cache/WebView/Default/HTTP Cache/Cache_Data or cache/WebView/Default/HTTP Cache for a profile below a webview or xwalk folder. For any other profile location no cache folder is searched for. When no cache folder is located the plugin is given none, and the Chromium reader then reads Cache/Cache_Data inside the profile folder if that folder is in the staged copy (this module does not request it); what each plugin returns in that case was not established here. A profile for which the plugin raises a database or value error is logged and skipped. A warning the Chromium reader issues through the logging module while the plugin runs, such as a cache file it could not open or damaged data in a LevelDB file that it skipped, is written to the log with the plugin name and profile path. The reader does not log everything it skips, so no warning does not establish that a profile was read in full. No rows does not establish that the site was not used. Folder and page number are the messageTab and pageNumber values in the cached request URL. A message found in several cached responses is reported once by message id (https://github.com/cclgroupltd/mister-skinnylegs/blob/482e7b37c6f8ac4fcf44e4046d00c9e4571f304f/mister_skinnylegs/plugins/roblox_plugin.py#L640-L653). Body is the plain text the plugin recovers from the HTML body, and links lists the link targets in it and the bare URLs in that text (https://github.com/cclgroupltd/mister-skinnylegs/blob/482e7b37c6f8ac4fcf44e4046d00c9e4571f304f/mister_skinnylegs/plugins/roblox_plugin.py#L610-L631). Created and updated are the values in the cached response, as the plugin gives them, and are not typed as times. One row was produced in testing, on a sample not listed here. One row does not check the fields against known data.',
        'paths': ('*/Default/Web Data', '*/app_*/Default/History', '*/app_*/Default/Local Storage/leveldb/CURRENT',
                  '*/app_*/Default/Session Storage/CURRENT', '*/app_*/Default/IndexedDB/*/CURRENT',
                  '*/app_*/Default/shared_proto_db/CURRENT'),
        'output_types': ['html', 'lava', 'tsv'],
        'artifact_icon': 'globe',
        'sample_data': {
            'anne_a15': 'Android 15 | 0 rows',
            'dragna_pixel9a_a16': 'Android 16 | 0 rows',
            'pixel7a_a14': 'Android 14 | 0 rows',
            's20fe_a13': 'Android 13 | 0 rows',
        },
    },
    'roblox_profile_visits_msl_plugin': {
        'name': 'Browser Data - Roblox Profile Visits (Mister Skinnylegs)',
        'description': 'Reports the History visits whose URL contains roblox.com/users/<id>/profile in each matched Chromium profile folder, with the user id taken from the URL; the host is not checked',
        'author': 'Mister Skinnylegs Contributors',
        'creation_date': '2026-12-17',
        'last_update_date': '2026-12-17',
        'requirements': 'mister_skinnylegs @ git+https://github.com/cclgroupltd/mister-skinnylegs.git@482e7b37c6f8ac4fcf44e4046d00c9e4571f304f',
        'category': 'MSL Web Artifacts',
        'notes': 'The named mister-skinnylegs plugin is run once for each matched Chromium profile folder. A folder named Default is matched when it holds a Web Data file, or when it lies anywhere below a folder whose name starts with app_ (such as app_webview) and holds a History file or the CURRENT file of a Local Storage, Session Storage, IndexedDB or shared_proto_db LevelDB folder. Where an extraction holds the same profile folder under more than one storage path, only the copy under the path this module ranks first (data/data before data/user/0 and data_mirror) is read, and a store present only under another path is not read. A Chromium profile under any other folder name is not read. Where a description names the cache, that is the cache folder this module locates from the profile path: cache/Cache/Cache_Data or cache/Cache under the package folder for a profile below app_chrome, and cache/WebView/Default/HTTP Cache/Cache_Data or cache/WebView/Default/HTTP Cache for a profile below a webview or xwalk folder. For any other profile location no cache folder is searched for. When no cache folder is located the plugin is given none, and the Chromium reader then reads Cache/Cache_Data inside the profile folder if that folder is in the staged copy (this module does not request it); what each plugin returns in that case was not established here. A profile for which the plugin raises a database or value error is logged and skipped. A warning the Chromium reader issues through the logging module while the plugin runs, such as a cache file it could not open or damaged data in a LevelDB file that it skipped, is written to the log with the plugin name and profile path. The reader does not log everything it skips, so no warning does not establish that a profile was read in full. No rows does not establish that the site was not used. The visit time column is a History visit time. Chromium stores the History visit time as a count from 1601-01-01 00:00:00 UTC (https://github.com/chromium/chromium/blob/49d8f5e58b78cc88a965952b2f242decd4347200/base/time/time.h#L5-L7), in microseconds (https://github.com/chromium/chromium/blob/49d8f5e58b78cc88a965952b2f242decd4347200/components/history/core/browser/visit_database.cc#L276, https://github.com/chromium/chromium/blob/49d8f5e58b78cc88a965952b2f242decd4347200/sql/statement.cc#L555-L561). The pinned Chromium reader (ccl_chromium_reader 9e02ddf7, requirements-msl-lock.txt) decodes them into a time with no zone, and this module reports it as UTC. A time of exactly 1601-01-01 00:00:00, which the reader gives for a stored 0, is left empty. LAVA holds these times to the whole second; the TSV and HTML reports keep the fraction. The typed time columns are placed first. No Roblox row was produced on any image tested, so the fields were not checked against data.',
        'paths': ('*/Default/Web Data', '*/app_*/Default/History', '*/app_*/Default/Local Storage/leveldb/CURRENT',
                  '*/app_*/Default/Session Storage/CURRENT', '*/app_*/Default/IndexedDB/*/CURRENT',
                  '*/app_*/Default/shared_proto_db/CURRENT'),
        'output_types': ['html', 'lava', 'tsv'],
        'artifact_icon': 'globe',
        'sample_data': {
            'anne_a15': 'Android 15 | 0 rows',
            'dragna_pixel9a_a16': 'Android 16 | 0 rows',
            'pixel7a_a14': 'Android 14 | 0 rows',
            's20fe_a13': 'Android 13 | 0 rows',
        },
    },
}

import datetime
import io
import logging
import pathlib
import re
import sqlite3

from scripts.ilapfuncs import artifact_processor, logfunc, check_in_embedded_media
from scripts.context import Context
from scripts.artifacts.storagePathViews import canonical_path, unique_files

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
    'roblox_chat_conversations_msl_plugin': 'Roblox Chat Conversations',
    'roblox_chat_messages_msl_plugin': 'Roblox Chat Messages',
    'roblox_chat_users_msl_plugin': 'Roblox Chat Users',
    'roblox_private_messages_msl_plugin': 'Roblox Private Messages',
    'roblox_profile_visits_msl_plugin': 'Roblox Profile Visits',
}


# Columns typed as datetime, per plugin. Each is a Chromium time decoded by ccl_chromium_reader
# (History visit, cache request or response, download start or end), a Unix time the plugin
# decodes (Google searches, Reddit), and returned as datetimes with no zone.
_TIME_FIELDS = {
    'Bing searches': {'timestamp'},
    'Duckduckgo searches': {'timestamp'},
    'Google searches': {'timestamp', 'ei session start timestamp', 'sxsrf timestamp'},
    'Google Drive Files and Folders': {'timestamp'},
    'Dropbox Thumbnails': {'cache request time', 'cache response time'},
    'Google Drive Thumbnails': {'cache request time', 'cache response time'},
    'O365-Sharepoint recent files': {'cache request timestamp', 'cache response timestamp'},
    'O365-Sharepoint user activity': {'timestamp', 'cache request timestamp', 'cache response timestamp',
                                      'download_start_timestamp', 'download_end_timestamp'},
    'History': {'visit time'},
    'Downloads': {'start time', 'end time'},
    'ChatGPT Chat Information': {'History Timestamp'},
    'DeepSeek Chat Session Information': {'History Timestamp'},
    'Reddit Chat Messages': {'timestamp utc'},
    'Roblox Profile Visits': {'visit time'},
}

_CHROME_EPOCH = datetime.datetime(1601, 1, 1)
_UNIX_EPOCH = datetime.datetime(1970, 1, 1)

# The Roblox plugin returns a conversation's sort_index as "last activity", decoded as Unix
# milliseconds (roblox_plugin.py _decode_unix_ms). Neither the unit nor what the value marks is
# sourced, so the stored number is reported instead, recovered from the plugin's decode.
_ROBLOX_SORT_INDEX_FIELD = 'sort index (as stored)'


def _roblox_sort_index(value):
    """The sort_index the Roblox plugin decoded into a datetime, as the stored number."""
    if not isinstance(value, datetime.datetime):
        return None
    delta = value - _UNIX_EPOCH
    ms, remainder = divmod(delta, datetime.timedelta(milliseconds=1))
    return ms if not remainder else delta / datetime.timedelta(milliseconds=1)

# Google searches rows with none of these report no search term (from mister_skinnylegs 482e7b3 the
# plugin returns a row whether or not the URL has a q parameter), and the report has no URL column
# to show what they were.
_GOOGLE_SEARCH_TERM_FIELDS = ('search term', 'original search term (oq)', 'ai mode follow-up query (mq)',
                              'decoded search term (gs_lp)', 'decoded search term (gs_lcp)')


def _msl_utc(value):
    """A zone-less datetime from the reader as UTC; None for anything else or for a stored 0."""
    if not isinstance(value, datetime.datetime):
        return None
    if value.tzinfo is not None:
        return value.astimezone(datetime.timezone.utc)
    if value == _CHROME_EPOCH:
        return None
    return value.replace(tzinfo=datetime.timezone.utc)


def _shared_proto_db_path(value):
    """Undo the reader's UTF-16 decode of a download path from shared_proto_db.

    On Android, Chromium pickles a path as a byte count and its bytes, padded to four
    bytes. The pinned reader decodes those bytes as UTF-16-LE (download_common.from_pb, its
    default when iter_downloads passes no utf16_paths). Encoding back gives the stored bytes
    plus padding. None when they are not UTF-8, so no misdecoded path is reported."""
    if not isinstance(value, str) or not value:
        return value
    try:
        return value.encode('utf-16-le', 'surrogatepass').rstrip(b'\x00').decode('utf-8')
    except UnicodeError:
        return None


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


@artifact_processor
def roblox_chat_conversations_msl_plugin(context):
    return process(func_to_msl["roblox_chat_conversations_msl_plugin"], context)


@artifact_processor
def roblox_chat_messages_msl_plugin(context):
    return process(func_to_msl["roblox_chat_messages_msl_plugin"], context)


@artifact_processor
def roblox_chat_users_msl_plugin(context):
    return process(func_to_msl["roblox_chat_users_msl_plugin"], context)


@artifact_processor
def roblox_private_messages_msl_plugin(context):
    return process(func_to_msl["roblox_private_messages_msl_plugin"], context)


@artifact_processor
def roblox_profile_visits_msl_plugin(context):
    return process(func_to_msl["roblox_profile_visits_msl_plugin"], context)


def _profile_folders(context):
    """The profile folder of each matched file, once per profile, in first-match order.

    Each pattern names a file inside a profile folder named Default (Web Data, History, or the
    CURRENT file of a LevelDB folder), so the profile is the nearest parent named Default.
    One profile matches through several files, and an extraction can hold it under more than
    one storage path (data/data and data/user/0); it is read once, under the path
    storagePathViews.canonical_path ranks first.
    """
    best = {}
    for hit_path in unique_files(context):
        folder = next((p for p in pathlib.Path(hit_path).parents if p.name == "Default"), None)
        if folder is None:
            continue
        key, rank = canonical_path(context.get_relative_path(str(folder)))
        if key not in best or rank < best[key][0]:
            best[key] = (rank, folder)
    return [folder for _rank, folder in best.values()]


def process(plugin_name: str, context: Context):
    data_headers = [PROFILE_PATH_ROW_HEADER]
    header_keys = {PROFILE_PATH_ROW_HEADER}
    time_fields = _TIME_FIELDS.get(plugin_name, set())
    data_rows = []
    source_files = []
    seeker = context.get_seeker()
    for profile_folder in _profile_folders(context):

        # force the seeker to get what we need for processing
        rel_profile_path = context.get_relative_path(str(profile_folder))
        #seeker.search(str(pathlib.Path("*", rel_profile_path, "**")))
        seeker.search(str(pathlib.Path("*", rel_profile_path, "Session Storage", "**")))
        seeker.search(str(pathlib.Path("*", rel_profile_path, "Local Storage", "**")))
        seeker.search(str(pathlib.Path("*", rel_profile_path, "IndexedDB", "**")))
        seeker.search(str(pathlib.Path("*", rel_profile_path, "History")))
        seeker.search(str(pathlib.Path("*", rel_profile_path, "shared_proto_db", "**")))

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
            if spec.name == 'Google searches' and not any(o.get(k) for k in _GOOGLE_SEARCH_TERM_FIELDS):
                continue

            if spec.name == 'Roblox Chat Conversations' and 'last activity' in o:
                o = {(_ROBLOX_SORT_INDEX_FIELD if k == 'last activity' else k):
                     (_roblox_sort_index(v) if k == 'last activity' else v) for k, v in o.items()}
            for k in o.keys():
                if k not in header_keys:
                    header_keys.add(k)
                    if k in (spec.media_field_names or []):
                        data_headers.append((k, "media"))
                    elif k in time_fields:
                        data_headers.append((k, "datetime"))
                    else:
                        data_headers.append(k)

            location = o.get('record location')
            location = getattr(location, 'friendly_string', location)
            if spec.name == 'Downloads' and str(location or '').startswith('Leveldb'):
                o['download location'] = _shared_proto_db_path(o.get('download location'))
            o[PROFILE_PATH_ROW_HEADER] = rel_profile_path  # add the profile path in for reporting
            row = []
            for header in data_headers:
                key = header[0] if isinstance(header, tuple) else header
                value = o.get(key)
                if isinstance(value, mister_skinnylegs.util.profile_folder_protocols.ArtifactLocationProtocol):
                    value = value.friendly_string
                if key in time_fields:
                    value = _msl_utc(value)
                row.append(value)
            data_rows.append(tuple(row))
            if profile_folder not in source_files:
                source_files.append(profile_folder)

    # Headers can grow while rows are collected, so pad earlier (shorter) rows to keep
    # every row aligned with the final header list
    data_rows = [row + (None,) * (len(data_headers) - len(row)) for row in data_rows]

    # Typed time columns go first, as the plugin's own key order puts them anywhere
    order = sorted(range(len(data_headers)),
                   key=lambda i: 0 if isinstance(data_headers[i], tuple) and data_headers[i][1] == "datetime" else 1)
    data_headers = [data_headers[i] for i in order]
    data_rows = [tuple(row[i] for i in order) for row in data_rows]

    # Newline-joined so artifact_processor can relativize each path individually
    return data_headers, data_rows, "\n".join(str(x) for x in source_files)

