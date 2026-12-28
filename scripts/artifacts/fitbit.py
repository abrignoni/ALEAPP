__artifacts_v2__ = {'get_fitbit_activity': {'name': 'Fitbit - Activity',
                         'description': 'Exercises recorded by the Fitbit app on the phone, with start time, '
                                        'duration, distance, steps, calories and heart rate',
                         'author': '@AlexisBrignoni / @segumarc / Ganeshbs17, @AlexisBrignoni, Codex',
                         'creation_date': '2021-04-23',
                         'last_update_date': '2026-12-22',
                         'requirements': 'none',
                         'category': 'Health & Fitness',
                         'notes': 'One row per exercise, from ACTIVITY_LOG_ENTRY in activity_db and the '
                                  'exercise table in the newer activity_database. An exercise with the same '
                                  'ID in both is listed once. Start Time Source says where the start came '
                                  'from. In the older table LOG_DATE is the start on some rows and within '
                                  "seconds of the record's creation time (TIME_CREATED, shown as Record "
                                  "Created) on others, so it is not used alone. 'Newer database' is "
                                  "exercise.startTime for the same ID. 'GPS session' is "
                                  "EXERCISE_SESSION.START_TIME of the linked session in exercise_db. 'Log "
                                  "date' is LOG_DATE, used when it shows the same clock time as the start "
                                  'stored elsewhere on the row, or differs from it by whole quarter hours, '
                                  'as it would for a phone in another time zone. A record created by chance '
                                  'a whole number of quarter hours after the start, within 2 seconds, would '
                                  "also be shown this way. 'Stored local date and time' is worked out: the "
                                  "row's heart rate link holds the start's local date and time, and the time "
                                  "zone of the account's profile (PROFILE.TIME_ZONE in fitbit-db) turns it "
                                  'into UTC, so it is off by the difference if the phone was in another '
                                  "zone. 'Log date, not checked' is LOG_DATE when none of these can be used "
                                  "and it is earlier than Record Created by at least the exercise's length; "
                                  "no image in sample_data has such a row. 'Not established' rows have no "
                                  "start; Record Created is the record's creation time, not the start. "
                                  'Active Duration and Total Duration are ACTIVE_DURATION and DURATION, in '
                                  'seconds: DURATION equals the length of the linked GPS session where there '
                                  'is one, and both equal duration and totalDuration of the newer table on '
                                  'the exercises held in both. Calories is CALORIES, or CALORIES_ON_SERVER '
                                  'when CALORIES is -1. Distance is in kilometers unless a unit is shown; '
                                  'every row of the images in sample_data is in kilometers. Steps on a row '
                                  'found only in the newer database come from exercise_details. Heart Rate '
                                  'Zones lists the minutes in each zone. When an exercise is in both, a '
                                  'value the older table leaves empty is taken from the newer one. Record '
                                  'Created, speed, pace and active minutes are only in the older table. The '
                                  'databases of every Android user are read, and a row that several copies '
                                  'of one database share is listed once. Every image in sample_data holds '
                                  'user 0 only.',
                         'paths': ('*/com.fitbit.FitbitMobile/databases/activity_db*',
                                   '*/com.fitbit.FitbitMobile/databases/activity_database*',
                                   '*/com.fitbit.FitbitMobile/databases/exercise_db*',
                                   '*/com.fitbit.FitbitMobile/databases/fitbit-db*'),
                         'output_types': 'standard',
                         'artifact_icon': 'activity',
                         'sample_data': {'hickman_a13': 'Android 13 | com.fitbit.FitbitMobile | 21 rows',
                                         'kevin_pocox7_a15': 'Android 15 | com.fitbit.FitbitMobile | 78 rows',
                                         'pixel3_a11': 'Android 11 | com.fitbit.FitbitMobile | 14 rows',
                                         'pixel3_a12': 'Android 12 | com.fitbit.FitbitMobile | 24 rows',
                                         'pixel7a_a14': 'Android 14 | com.fitbit.FitbitMobile | 16 rows',
                                         'russell_a14': 'Android 14 | com.fitbit.FitbitMobile | 14 rows',
                                         'russell_pixel6a_a13': 'Android 13 | com.fitbit.FitbitMobile | 14 '
                                                                'rows',
                                         'userb2_a13': 'Android 13 | com.fitbit.FitbitMobile | 3 rows'},
                         'multiline_columns': ['Heart Rate Zones']},
 'get_fitbit_device': {'name': 'Fitbit - Device Info',
                       'description': 'Fitbit devices paired with the app on the phone, with last sync time '
                                      'and battery level',
                       'author': '@AlexisBrignoni / @segumarc / Ganeshbs17, @AlexisBrignoni, Codex',
                       'creation_date': '2021-04-23',
                       'last_update_date': '2026-12-22',
                       'requirements': 'none',
                       'category': 'Health & Fitness',
                       'notes': 'One row per row of core_device in device_database. Last Synced Timestamp is '
                                'read as Unix milliseconds. Device Type is stored as text or as bytes '
                                'holding text and is shown as text. The databases of every Android user are '
                                'read, and a row that several copies of one database share is listed once. '
                                'Every image in sample_data holds user 0 only.',
                       'paths': ('*/com.fitbit.FitbitMobile/databases/device_database*',),
                       'output_types': 'standard',
                       'artifact_icon': 'device-watch',
                       'sample_data': {'hickman_a13': 'Android 13 | com.fitbit.FitbitMobile | 1 row',
                                       'kevin_pocox7_a15': 'Android 15 | com.fitbit.FitbitMobile | 2 rows',
                                       'pixel3_a12': 'Android 12 | com.fitbit.FitbitMobile | 1 row',
                                       'pixel7a_a14': 'Android 14 | com.fitbit.FitbitMobile | 1 row',
                                       'russell_a14': 'Android 14 | com.fitbit.FitbitMobile | 1 row',
                                       'russell_pixel6a_a13': 'Android 13 | com.fitbit.FitbitMobile | 1 row',
                                       'samsunga53_a14': 'Android 14 | com.fitbit.FitbitMobile | 1 row',
                                       'userb2_a13': 'Android 13 | com.fitbit.FitbitMobile | 1 row'}},
 'get_fitbit_exercise': {'name': 'Fitbit - Exercise GPS',
                         'description': 'GPS points of exercises recorded by the Fitbit app on the phone',
                         'author': '@AlexisBrignoni / @segumarc / Ganeshbs17, @AlexisBrignoni, Codex',
                         'creation_date': '2021-04-23',
                         'last_update_date': '2026-12-22',
                         'requirements': 'none',
                         'category': 'Health & Fitness',
                         'notes': 'Points come from EXERCISE_EVENT in exercise_db and exercise_track_point '
                                  'in the newer activity_database. When the older session of an exercise has '
                                  'a point in the same second, the newer copy of that point is left out. '
                                  "Session ID is the older session's ID when the exercise has one, otherwise "
                                  'the Log ID shown in Fitbit - Activity. Accuracy and Altitude are shown in '
                                  "meters. The app's databases do not name the units. On pixel7a_a14, on "
                                  'points held in both, the older accuracy is about 3,281 times the newer '
                                  'one and the older altitude 1,000 times, which fits feet and kilometers '
                                  'for accuracy and meters and kilometers for altitude. Label is stored only '
                                  'in the older database. Pace is stored and not shown, because Speed gives '
                                  'the same information. The databases of every Android user are read, and a '
                                  'row that several copies of one database share is listed once. Every image '
                                  'in sample_data holds user 0 only.',
                         'paths': ('*/com.fitbit.FitbitMobile/databases/exercise_db*',
                                   '*/com.fitbit.FitbitMobile/databases/activity_db*',
                                   '*/com.fitbit.FitbitMobile/databases/activity_database*'),
                         'output_types': 'all',
                         'artifact_icon': 'map-pin',
                         'sample_data': {'hickman_a13': 'Android 13 | com.fitbit.FitbitMobile | 14086 rows',
                                         'kevin_pocox7_a15': 'Android 15 | com.fitbit.FitbitMobile | 2896 '
                                                             'rows',
                                         'pixel3_a12': 'Android 12 | com.fitbit.FitbitMobile | 16928 rows',
                                         'pixel7a_a14': 'Android 14 | com.fitbit.FitbitMobile | 6535 rows',
                                         'russell_a14': 'Android 14 | com.fitbit.FitbitMobile | 10455 rows',
                                         'russell_pixel6a_a13': 'Android 13 | com.fitbit.FitbitMobile | '
                                                                '10455 rows'}},
 'get_fitbit_routes': {'name': 'Fitbit - Exercise Routes',
                       'description': 'Route map of each exercise with GPS points recorded by the Fitbit app '
                                      'on the phone',
                       'author': '@AlexisBrignoni / @segumarc / Ganeshbs17, @AlexisBrignoni, Codex',
                       'creation_date': '2021-04-23',
                       'last_update_date': '2026-12-22',
                       'requirements': 'none',
                       'category': 'Health & Fitness',
                       'notes': 'One row per exercise session, drawn from the points listed in Fitbit - '
                                'Exercise GPS that have a latitude and longitude other than 0. Start Time '
                                'and End Time are the times of the first and last point drawn. Latitude and '
                                "Longitude are those of the first point. Session ID is the older session's "
                                'ID when the exercise has one, otherwise the Log ID shown in Fitbit - '
                                'Activity. The databases of every Android user are read, and a row that '
                                'several copies of one database share is listed once. Every image in '
                                'sample_data holds user 0 only.',
                       'sample_data': {'hickman_a13': 'Android 13 | com.fitbit.FitbitMobile | 10 rows',
                                       'kevin_pocox7_a15': 'Android 15 | com.fitbit.FitbitMobile | 2 rows',
                                       'pixel3_a12': 'Android 12 | com.fitbit.FitbitMobile | 12 rows',
                                       'pixel7a_a14': 'Android 14 | com.fitbit.FitbitMobile | 4 rows',
                                       'russell_a14': 'Android 14 | com.fitbit.FitbitMobile | 7 rows',
                                       'russell_pixel6a_a13': 'Android 13 | com.fitbit.FitbitMobile | 7 '
                                                              'rows'},
                       'paths': ('*/com.fitbit.FitbitMobile/databases/exercise_db*',
                                 '*/com.fitbit.FitbitMobile/databases/activity_db*',
                                 '*/com.fitbit.FitbitMobile/databases/activity_database*'),
                       'output_types': 'standard',
                       'artifact_icon': 'map'},
 'get_fitbit_heart': {'name': 'Fitbit - Resting Heart Rate',
                      'description': 'Resting heart rate for each day, as kept by the Fitbit app on the '
                                     'phone',
                      'author': '@AlexisBrignoni / @segumarc / Ganeshbs17, @AlexisBrignoni, Codex',
                      'creation_date': '2021-04-23',
                      'last_update_date': '2026-12-22',
                      'requirements': 'none',
                      'category': 'Health & Fitness',
                      'notes': 'One row per day with a resting heart rate above 0, from '
                               'HEART_RATE_DAILY_SUMMARY in heart_rate_db and resting_heart_rate in the '
                               'newer health-metrics-database. A day in both is listed once, with the newer '
                               'value. Days stored with a resting heart rate of 0 are left out. The older '
                               "table's average heart rate was 0 on every row of the images in sample_data "
                               'and is not shown. Date is a calendar date. The older table stores a time on '
                               "that day (12:00 in the account's time zone on every row of the images in "
                               'sample_data), which is read in that zone; without a zone the stored time is '
                               'shown in UTC. The databases of every Android user are read, and a row that '
                               'several copies of one database share is listed once. Every image in '
                               'sample_data holds user 0 only.',
                      'paths': ('*/com.fitbit.FitbitMobile/databases/heart_rate_db*',
                                '*/com.fitbit.FitbitMobile/databases/health-metrics-database*',
                                '*/com.fitbit.FitbitMobile/databases/fitbit-db*'),
                      'output_types': ['html', 'tsv', 'lava'],
                      'artifact_icon': 'heart',
                      'sample_data': {'hickman_a13': 'Android 13 | com.fitbit.FitbitMobile | 2 rows',
                                      'kevin_pocox7_a15': 'Android 15 | com.fitbit.FitbitMobile | 46 rows',
                                      'pixel3_a11': 'Android 11 | com.fitbit.FitbitMobile | 8 rows',
                                      'pixel3_a12': 'Android 12 | com.fitbit.FitbitMobile | 20 rows',
                                      'pixel7a_a14': 'Android 14 | com.fitbit.FitbitMobile | 4 rows',
                                      'russell_a14': 'Android 14 | com.fitbit.FitbitMobile | 15 rows',
                                      'russell_pixel6a_a13': 'Android 13 | com.fitbit.FitbitMobile | 15 '
                                                             'rows'}},
 'get_fitbit_sleep_detail': {'name': 'Fitbit - Sleep Detail',
                             'description': 'Sleep stages recorded by the Fitbit app on the phone',
                             'author': '@AlexisBrignoni / @segumarc / Ganeshbs17, @AlexisBrignoni, Codex',
                             'creation_date': '2021-04-23',
                             'last_update_date': '2026-12-22',
                             'requirements': 'none',
                             'category': 'Health & Fitness',
                             'notes': 'One row per stage, from SLEEP_LEVEL_DATA in the older sleep database '
                                      'and sleep_stage in the newer sleep-database. A sleep with stages in '
                                      'both is listed from the newer one. Seconds is the length of the '
                                      'stage. Level is as stored, and the two databases spell it differently '
                                      '(wake and STAGES_WAKE). Log ID is the sleep in Fitbit - Sleep '
                                      'Summary. The newer database stores times with their offset; both are '
                                      'shown in UTC. The databases of every Android user are read, and a row '
                                      'that several copies of one database share is listed once. Every image '
                                      'in sample_data holds user 0 only.',
                             'paths': ('*/com.fitbit.FitbitMobile/databases/sleep*',),
                             'output_types': 'standard',
                             'artifact_icon': 'moon',
                             'sample_data': {'hickman_a13': 'Android 13 | com.fitbit.FitbitMobile | 2169 '
                                                            'rows',
                                             'kevin_pocox7_a15': 'Android 15 | com.fitbit.FitbitMobile | '
                                                                 '2918 rows',
                                             'pixel3_a11': 'Android 11 | com.fitbit.FitbitMobile | 702 rows',
                                             'pixel3_a12': 'Android 12 | com.fitbit.FitbitMobile | 3284 rows',
                                             'pixel7a_a14': 'Android 14 | com.fitbit.FitbitMobile | 167 rows',
                                             'russell_a14': 'Android 14 | com.fitbit.FitbitMobile | 775 rows',
                                             'russell_pixel6a_a13': 'Android 13 | com.fitbit.FitbitMobile | '
                                                                    '775 rows'}},
 'get_fitbit_sleep_summary': {'name': 'Fitbit - Sleep Summary',
                              'description': 'Sleep periods recorded by the Fitbit app on the phone, with '
                                             'start, end and minutes asleep and awake',
                              'author': '@AlexisBrignoni / @segumarc / Ganeshbs17, @AlexisBrignoni, Codex',
                              'creation_date': '2021-04-23',
                              'last_update_date': '2026-12-22',
                              'requirements': 'none',
                              'category': 'Health & Fitness',
                              'notes': 'One row per sleep, from SLEEP_LOG in the older sleep database and '
                                       'sleep_log in the newer sleep-database. A sleep with the same ID in '
                                       'both is listed once, from the newer one. In the older table the end '
                                       'is START_TIME plus DURATION, both in milliseconds. The newer table '
                                       'stores its durations in seconds; they are shown in minutes. Minutes '
                                       'to Fall Asleep was 0 on every row of the images in sample_data. The '
                                       'databases of every Android user are read, and a row that several '
                                       'copies of one database share is listed once. Every image in '
                                       'sample_data holds user 0 only.',
                              'paths': ('*/com.fitbit.FitbitMobile/databases/sleep*',
                                        '*/com.fitbit.FitbitMobile/databases/fitbit-db*'),
                              'output_types': 'standard',
                              'artifact_icon': 'moon',
                              'sample_data': {'hickman_a13': 'Android 13 | com.fitbit.FitbitMobile | 42 rows',
                                              'kevin_pocox7_a15': 'Android 15 | com.fitbit.FitbitMobile | 68 '
                                                                  'rows',
                                              'pixel3_a11': 'Android 11 | com.fitbit.FitbitMobile | 14 rows',
                                              'pixel3_a12': 'Android 12 | com.fitbit.FitbitMobile | 64 rows',
                                              'pixel7a_a14': 'Android 14 | com.fitbit.FitbitMobile | 4 rows',
                                              'russell_a14': 'Android 14 | com.fitbit.FitbitMobile | 15 rows',
                                              'russell_pixel6a_a13': 'Android 13 | com.fitbit.FitbitMobile | '
                                                                     '15 rows'}},
 'get_fitbit_friends': {'name': 'Fitbit - Friends',
                        'description': 'Rows of the FRIEND table (phone)',
                        'author': '@AlexisBrignoni / @segumarc / Ganeshbs17, @AlexisBrignoni, Codex',
                        'creation_date': '2021-04-23',
                        'last_update_date': '2026-12-22',
                        'requirements': 'none',
                        'category': 'Health & Fitness',
                        'notes': "The table's own FRIEND column is shown in the Friend column as stored, so "
                                 'a row is not by itself a friend. No image checked has a row. The databases '
                                 'of every Android user are read, and a row that several copies of one '
                                 'database share is listed once.',
                        'paths': ('*/com.fitbit.FitbitMobile/databases/social_db*',),
                        'output_types': ['html', 'tsv', 'lava'],
                        'artifact_icon': 'users',
                        'sample_data': {'dragna_pixel9a_a16': 'Android 16 | com.fitbit.FitbitMobile | 0 rows',
                                        'hc_pixel8pro_a16': 'Android 16 | com.fitbit.FitbitMobile | 0 rows',
                                        'hc_pixel8pro_a17': 'Android 17 | com.fitbit.FitbitMobile | 0 rows',
                                        'hickman_a13': 'Android 13 | com.fitbit.FitbitMobile | 0 rows',
                                        'kevin_pocox7_a15': 'Android 15 | com.fitbit.FitbitMobile | 0 rows',
                                        'pixel3_a11': 'Android 11 | com.fitbit.FitbitMobile | 0 rows',
                                        'pixel3_a12': 'Android 12 | com.fitbit.FitbitMobile | 0 rows',
                                        'pixel7a_a14': 'Android 14 | com.fitbit.FitbitMobile | 0 rows',
                                        'russell_a14': 'Android 14 | com.fitbit.FitbitMobile | 0 rows',
                                        'russell_pixel6a_a13': 'Android 13 | com.fitbit.FitbitMobile | 0 '
                                                               'rows',
                                        'samsunga53_a14': 'Android 14 | com.fitbit.FitbitMobile | 0 rows',
                                        'userb2_a13': 'Android 13 | com.fitbit.FitbitMobile | 0 rows'}},
 'get_fitbit_user': {'name': 'Fitbit - User Profile',
                     'description': 'Fitbit account profile kept on the phone: name, email, date of birth '
                                    'and account details',
                     'author': '@AlexisBrignoni / @segumarc / Ganeshbs17, @AlexisBrignoni, Codex',
                     'creation_date': '2021-04-23',
                     'last_update_date': '2026-12-22',
                     'requirements': 'none',
                     'category': 'Health & Fitness',
                     'notes': 'One row per profile in each of three databases, named in the Database column: '
                              'PROFILE in fitbit-db, USER_PROFILE in social_db and UserProfile in '
                              'user_profile_database. They can hold the same account, so rows are not '
                              'separate people. Last Updated is TIME_UPDATED, LAST_UPDATED or, for '
                              'user_profile_database, insertionTime. Date of Birth and Joined Date are '
                              "calendar dates. social_db stores them as a midnight in the account's time "
                              'zone, which is taken from fitbit-db; without it the stored time is shown in '
                              'UTC. Height and Weight are as stored; the unit is not shown. A column is '
                              'blank when that database does not store it. Country, State, City, Phone '
                              'Number and About Me were empty on every row of the images in sample_data. The '
                              'sign-in tokens in fitbit-db are not read. The databases of every Android user '
                              'are read, and a row that several copies of one database share is listed once. '
                              'Every image in sample_data holds user 0 only.',
                     'paths': ('*/com.fitbit.FitbitMobile/databases/social_db*',
                               '*/com.fitbit.FitbitMobile/databases/fitbit-db*',
                               '*/com.fitbit.FitbitMobile/databases/user_profile_database*'),
                     'output_types': 'standard',
                     'artifact_icon': 'user',
                     'sample_data': {'hickman_a13': 'Android 13 | com.fitbit.FitbitMobile | 2 rows',
                                     'kevin_pocox7_a15': 'Android 15 | com.fitbit.FitbitMobile | 3 rows',
                                     'pixel3_a11': 'Android 11 | com.fitbit.FitbitMobile | 2 rows',
                                     'pixel3_a12': 'Android 12 | com.fitbit.FitbitMobile | 1 row',
                                     'pixel7a_a14': 'Android 14 | com.fitbit.FitbitMobile | 2 rows',
                                     'russell_a14': 'Android 14 | com.fitbit.FitbitMobile | 2 rows',
                                     'russell_pixel6a_a13': 'Android 13 | com.fitbit.FitbitMobile | 2 rows',
                                     'samsunga53_a14': 'Android 14 | com.fitbit.FitbitMobile | 2 rows',
                                     'userb2_a13': 'Android 13 | com.fitbit.FitbitMobile | 2 rows'}},
 'get_fitbit_steps': {'name': 'Fitbit - Steps',
                      'description': 'Pedometer minute data (phone)',
                      'author': '@AlexisBrignoni / @segumarc / Ganeshbs17, @AlexisBrignoni, Codex',
                      'creation_date': '2021-04-23',
                      'last_update_date': '2026-12-22',
                      'requirements': 'none',
                      'category': 'Health & Fitness',
                      'notes': 'Timestamps are read as Unix milliseconds. No image checked has a row. The '
                               'databases of every Android user are read, and a row that several copies of '
                               'one database share is listed once.',
                      'paths': ('*/com.fitbit.FitbitMobile/databases/mobile_track_db*',),
                      'output_types': 'standard',
                      'artifact_icon': 'activity',
                      'sample_data': {'russell_a14': 'Android 14 | com.fitbit.FitbitMobile | 0 rows',
                                      'russell_pixel6a_a13': 'Android 13 | com.fitbit.FitbitMobile | 0 '
                                                             'rows'}},
 'get_fitbit_heart_readings': {'name': 'Fitbit - Heart Rate Readings',
                               'description': 'Heart rate readings through the day, from the newer Fitbit '
                                              'database on the phone',
                               'author': '@AlexisBrignoni, Claude',
                               'creation_date': '2026-12-22',
                               'last_update_date': '2026-12-22',
                               'requirements': 'none',
                               'category': 'Health & Fitness',
                               'notes': 'One row per row of heart_rate_metrics in health-metrics-database. '
                                        'Local Time is the stored date and time, which has no time zone. On '
                                        'kevin_pocox7_a15 the readings inside six exercises average within '
                                        'about 4 beats of the average heart rate stored for them when read '
                                        'at the UTC offset stored with those exercises; read as UTC, no '
                                        'reading falls inside any of them. A phone that changed zone can '
                                        'hold readings in more than one. Resolution is as stored: '
                                        'ONE_SECOND, ONE_MINUTE or FIVE_MINUTE. The databases of every '
                                        'Android user are read, and a row that several copies of one '
                                        'database share is listed once. Every image in sample_data holds '
                                        'user 0 only.',
                               'paths': ('*/com.fitbit.FitbitMobile/databases/health-metrics-database*',),
                               'output_types': ['html', 'tsv', 'lava'],
                               'artifact_icon': 'heart',
                               'sample_data': {'kevin_pocox7_a15': 'Android 15 | com.fitbit.FitbitMobile | '
                                                                   '65870 rows',
                                               'pixel7a_a14': 'Android 14 | com.fitbit.FitbitMobile | 8364 '
                                                              'rows'}},
 'get_fitbit_heart_readings_older': {'name': 'Fitbit - Heart Rate Readings (Older App)',
                                     'description': 'Heart rate readings through the day, from the older '
                                                    'Fitbit databases on the phone',
                                     'author': '@AlexisBrignoni, Claude',
                                     'creation_date': '2026-12-22',
                                     'last_update_date': '2026-12-22',
                                     'requirements': 'none',
                                     'category': 'Health & Fitness',
                                     'notes': 'Rows with OBJECT_TYPE 18 in TIME_SERIES_OBJECT (fitbit-db) '
                                              'and SWAP_TIME_SERIES_OBJECT (fibit-swap-db); a reading in '
                                              "both is listed once. In the app's own code (the APK on "
                                              'kevin_pocox7_a15) type 18 is HEART_RATE_INTRADAY. Timestamp '
                                              'is Unix milliseconds. On five of the images in sample_data '
                                              'the readings during exercises average within about 4 beats of '
                                              'the average heart rate stored for them. Readings at the same '
                                              'time with different values are both listed. Other types in '
                                              'these tables are not read. The databases of every Android '
                                              'user are read, and a row that several copies of one database '
                                              'share is listed once. Every image in sample_data holds user 0 '
                                              'only.',
                                     'paths': ('*/com.fitbit.FitbitMobile/databases/fitbit-db*',
                                               '*/com.fitbit.FitbitMobile/databases/fibit-swap-db*'),
                                     'output_types': 'standard',
                                     'artifact_icon': 'heart',
                                     'sample_data': {'hickman_a13': 'Android 13 | com.fitbit.FitbitMobile | '
                                                                    '2903 rows',
                                                     'pixel3_a11': 'Android 11 | com.fitbit.FitbitMobile | '
                                                                   '4459 rows',
                                                     'pixel3_a12': 'Android 12 | com.fitbit.FitbitMobile | '
                                                                   '9053 rows',
                                                     'pixel7a_a14': 'Android 14 | com.fitbit.FitbitMobile | '
                                                                    '406 rows',
                                                     'russell_a14': 'Android 14 | com.fitbit.FitbitMobile | '
                                                                    '3529 rows',
                                                     'russell_pixel6a_a13': 'Android 13 | '
                                                                            'com.fitbit.FitbitMobile | 3529 '
                                                                            'rows'}},
 'get_fitbit_hourly_steps': {'name': 'Fitbit - Hourly Steps',
                             'description': 'Steps counted in each hour, as kept by the Fitbit app on the '
                                            'phone',
                             'author': '@AlexisBrignoni, Claude',
                             'creation_date': '2026-12-22',
                             'last_update_date': '2026-12-22',
                             'requirements': 'none',
                             'category': 'Health & Fitness',
                             'notes': 'From HourlyActivitySteps in activity_database and daily_steps in '
                                      'hourly_activity.db. An hour in both is listed once, with the value '
                                      'from activity_database. The hour is as stored, with no time zone. '
                                      'HourlyActivitySteps names it localTime; that daily_steps also holds '
                                      'local time is not established. No image in sample_data has an hour in '
                                      'both. The databases of every Android user are read, and a row that '
                                      'several copies of one database share is listed once. Every image in '
                                      'sample_data holds user 0 only.',
                             'paths': ('*/com.fitbit.FitbitMobile/databases/activity_database*',
                                       '*/com.fitbit.FitbitMobile/databases/hourly_activity.db*'),
                             'output_types': ['html', 'tsv', 'lava'],
                             'artifact_icon': 'activity',
                             'sample_data': {'hickman_a13': 'Android 13 | com.fitbit.FitbitMobile | 48 rows',
                                             'kevin_pocox7_a15': 'Android 15 | com.fitbit.FitbitMobile | 129 '
                                                                 'rows',
                                             'pixel3_a12': 'Android 12 | com.fitbit.FitbitMobile | 48 rows',
                                             'pixel7a_a14': 'Android 14 | com.fitbit.FitbitMobile | 153 rows',
                                             'russell_a14': 'Android 14 | com.fitbit.FitbitMobile | 312 rows',
                                             'russell_pixel6a_a13': 'Android 13 | com.fitbit.FitbitMobile | '
                                                                    '312 rows',
                                             'userb2_a13': 'Android 13 | com.fitbit.FitbitMobile | 48 rows'}},
 'get_fitbit_daily_totals': {'name': 'Fitbit - Daily Totals',
                             'description': 'Steps, distance, calories, floors and active minutes for each '
                                            'day, as kept by the Fitbit app on the phone',
                             'author': '@AlexisBrignoni, Claude',
                             'creation_date': '2026-12-22',
                             'last_update_date': '2026-12-22',
                             'requirements': 'none',
                             'category': 'Health & Fitness',
                             'notes': 'One row per day, from StepsPerDay, DistancePerDay, CaloriesPerDay and '
                                      'FloorsPerDay in activity_database, and from GOAL in fitbit-db. When '
                                      'both hold a value for a day, the activity_database value is shown. '
                                      'Values are as stored; whether a day was complete when it was stored '
                                      'is not established. Very Active Minutes is the result of the goal of '
                                      'that name. Step Goal is the step target of that day. A blank means '
                                      'that no value, or a goal result of 0, was stored. Date is a calendar '
                                      "date. GOAL stores it as a time, midnight in the account's time zone "
                                      'on all but one row checked, and it is read in that zone. The '
                                      'databases of every Android user are read, and a row that several '
                                      'copies of one database share is listed once. Every image in '
                                      'sample_data holds user 0 only.',
                             'paths': ('*/com.fitbit.FitbitMobile/databases/activity_database*',
                                       '*/com.fitbit.FitbitMobile/databases/fitbit-db*'),
                             'output_types': ['html', 'tsv', 'lava'],
                             'artifact_icon': 'calendar',
                             'sample_data': {'hickman_a13': 'Android 13 | com.fitbit.FitbitMobile | 7 rows',
                                             'kevin_pocox7_a15': 'Android 15 | com.fitbit.FitbitMobile | 58 '
                                                                 'rows',
                                             'pixel3_a11': 'Android 11 | com.fitbit.FitbitMobile | 6 rows',
                                             'pixel3_a12': 'Android 12 | com.fitbit.FitbitMobile | 8 rows',
                                             'pixel7a_a14': 'Android 14 | com.fitbit.FitbitMobile | 7 rows',
                                             'russell_a14': 'Android 14 | com.fitbit.FitbitMobile | 43 rows',
                                             'russell_pixel6a_a13': 'Android 13 | com.fitbit.FitbitMobile | '
                                                                    '29 rows',
                                             'samsunga53_a14': 'Android 14 | com.fitbit.FitbitMobile | 1 row',
                                             'userb2_a13': 'Android 13 | com.fitbit.FitbitMobile | 3 rows'}},
 'get_fitbit_watch_notifications': {'name': 'Fitbit - Notifications for Watch',
                                    'description': 'Phone notifications the Fitbit app recorded for the '
                                                   'watch, with app, title and text',
                                    'author': '@AlexisBrignoni, Claude',
                                    'creation_date': '2026-12-22',
                                    'last_update_date': '2026-12-22',
                                    'requirements': 'none',
                                    'category': 'Health & Fitness',
                                    'notes': 'One row per row of the notification table in '
                                             'device_notification.db. Posted is the timestamp in the stored '
                                             "record, which the app's own code (the APK on kevin_pocox7_a15) "
                                             "sets from Android's StatusBarNotification.getPostTime(), the "
                                             'time the notification was posted on the phone. App Name, '
                                             'Title, Subtitle and Message are as stored. A row does not show '
                                             'that the watch received the notification or that anyone read '
                                             'it. A record that is not JSON is shown whole in Message. The '
                                             'databases of every Android user are read, and a row that '
                                             'several copies of one database share is listed once. Every '
                                             'image in sample_data holds user 0 only.',
                                    'paths': ('*/com.fitbit.FitbitMobile/databases/device_notification.db*',),
                                    'output_types': 'standard',
                                    'artifact_icon': 'bell',
                                    'sample_data': {'kevin_pocox7_a15': 'Android 15 | '
                                                                        'com.fitbit.FitbitMobile | 24 rows'},
                                    'multiline_columns': ['Message']},
 'get_fitbit_wearos_profile': {'name': 'Fitbit - User Profile (Wear OS)',
                               'description': 'User profile (Wear OS)',
                               'author': '@AlexisBrignoni / @segumarc / Ganeshbs17, @AlexisBrignoni, Codex',
                               'creation_date': '2021-04-23',
                               'last_update_date': '2026-12-22',
                               'requirements': 'none',
                               'category': 'Health & Fitness',
                               'notes': 'No sample_data is recorded for this artifact; its values are '
                                        'reported as stored, and the database of every Android user is read.',
                               'paths': ('*/com.fitbit.FitbitMobile/databases/user.db*',),
                               'output_types': 'standard',
                               'artifact_icon': 'user'},
 'get_fitbit_wearos_activity': {'name': 'Fitbit - Activity History (Wear OS)',
                                'description': 'Activity/workout history (Wear OS)',
                                'author': '@AlexisBrignoni / @segumarc / Ganeshbs17, @AlexisBrignoni, Codex',
                                'creation_date': '2021-04-23',
                                'last_update_date': '2026-12-22',
                                'requirements': 'none',
                                'category': 'Health & Fitness',
                                'notes': 'ActivityExerciseEntity.duration is reported as stored under '
                                         "'Duration (as stored)' and again divided by 60000 under 'Duration "
                                         "/ 60000', with any remainder dropped. The divisor gives minutes "
                                         'only if the column holds milliseconds; the unit is not '
                                         'established, so the divided column is not labelled as minutes. No '
                                         'registered image was found to hold this database (20 zip images '
                                         'and 2 phone tar images listed on 2026-10-04). No sample_data is '
                                         'recorded for this artifact; its timestamps are read as Unix '
                                         'milliseconds without a tested sample, and the database of every '
                                         'Android user is read.',
                                'paths': ('*/com.fitbit.FitbitMobile/databases/user.db*',),
                                'output_types': 'standard',
                                'artifact_icon': 'activity'},
 'get_fitbit_wearos_daily': {'name': 'Fitbit - Daily Activity (Wear OS)',
                             'description': 'Daily sedentary summary (Wear OS)',
                             'author': '@AlexisBrignoni / @segumarc / Ganeshbs17, @AlexisBrignoni, Codex',
                             'creation_date': '2021-04-23',
                             'last_update_date': '2026-12-22',
                             'requirements': 'none',
                             'category': 'Health & Fitness',
                             'notes': 'SedentaryDataEntity.longestDuration is reported as stored; the '
                                      'database does not record its unit, so it is not labelled as minutes. '
                                      'The two totalMinutes* columns are named as minutes by the columns '
                                      'themselves. No sample_data is recorded for this artifact; its values '
                                      'are reported as stored, and the database of every Android user is '
                                      'read.',
                             'paths': ('*/com.fitbit.FitbitMobile/databases/user.db*',),
                             'output_types': 'standard',
                             'artifact_icon': 'activity'},
 'get_fitbit_wearos_hourly': {'name': 'Fitbit - Hourly Steps (Wear OS)',
                              'description': 'Hourly steps from JSON (Wear OS)',
                              'author': '@AlexisBrignoni / @segumarc / Ganeshbs17, @AlexisBrignoni, Codex',
                              'creation_date': '2021-04-23',
                              'last_update_date': '2026-12-22',
                              'requirements': 'none',
                              'category': 'Health & Fitness',
                              'notes': 'No sample_data is recorded for this artifact; its values are '
                                       'reported as stored, and the database of every Android user is read.',
                              'paths': ('*/com.fitbit.FitbitMobile/databases/user.db*',),
                              'output_types': 'standard',
                              'artifact_icon': 'activity'},
 'get_fitbit_wearos_sleep_logs': {'name': 'Fitbit - Sleep Logs (Wear OS)',
                                  'description': 'Sleep session logs (Wear OS)',
                                  'author': '@AlexisBrignoni / @segumarc / Ganeshbs17, @AlexisBrignoni, '
                                            'Codex',
                                  'creation_date': '2021-04-23',
                                  'last_update_date': '2026-12-22',
                                  'requirements': 'none',
                                  'category': 'Health & Fitness',
                                  'notes': 'No sample_data is recorded for this artifact; its timestamps are '
                                           'read as Unix milliseconds without a tested sample, and the '
                                           'database of every Android user is read.',
                                  'paths': ('*/com.fitbit.FitbitMobile/databases/user.db*',),
                                  'output_types': 'standard',
                                  'artifact_icon': 'moon'},
 'get_fitbit_wearos_workouts': {'name': 'Fitbit - Workouts (Wear OS)',
                                'description': 'Workout summaries (Wear OS)',
                                'author': '@AlexisBrignoni / @segumarc / Ganeshbs17, @AlexisBrignoni, Codex',
                                'creation_date': '2021-04-23',
                                'last_update_date': '2026-12-22',
                                'requirements': 'none',
                                'category': 'Health & Fitness',
                                'notes': 'The column headed Time is ExerciseSummaryEntity.time; what that '
                                         'time marks is not established. No registered image was found to '
                                         'hold this database (20 zip images and 2 phone tar images listed on '
                                         '2026-10-04). No sample_data is recorded for this artifact; its '
                                         'timestamps are read as Unix milliseconds without a tested sample, '
                                         'and the database of every Android user is read.',
                                'paths': ('*/com.fitbit.FitbitMobile/databases/passive_stats.db*',),
                                'output_types': 'standard',
                                'artifact_icon': 'activity'},
 'get_fitbit_wearos_gps': {'name': 'Fitbit - GPS Trackpoints (Wear OS)',
                           'description': 'GPS trackpoints (Wear OS)',
                           'author': '@AlexisBrignoni / @segumarc / Ganeshbs17, @AlexisBrignoni, Codex',
                           'creation_date': '2021-04-23',
                           'last_update_date': '2026-12-22',
                           'requirements': 'none',
                           'category': 'Health & Fitness',
                           'notes': 'No sample_data is recorded for this artifact; its timestamps are read '
                                    'as Unix milliseconds without a tested sample, and the database of every '
                                    'Android user is read.',
                           'paths': ('*/com.fitbit.FitbitMobile/databases/passive_stats.db*',),
                           'output_types': 'all',
                           'artifact_icon': 'map-pin'},
 'get_fitbit_wearos_gps_route': {'name': 'Fitbit - GPS Route (Wear OS)',
                                 'description': 'A route drawn through ExerciseGpsEntity trackpoints with '
                                                'nonzero latitude and longitude, as selected by the parser.',
                                 'author': '@AlexisBrignoni / @segumarc / Ganeshbs17, @AlexisBrignoni, Codex',
                                 'creation_date': '2021-04-23',
                                 'last_update_date': '2026-12-22',
                                 'requirements': 'none',
                                 'category': 'Health & Fitness',
                                 'notes': 'No sample_data is recorded for this artifact; its timestamps are '
                                          'read as Unix milliseconds without a tested sample, and the '
                                          'database of every Android user is read. Every selected trackpoint '
                                          'in the table is drawn as one route in time order; the query reads '
                                          'no session column, so the route is not split by exercise session '
                                          'and can join points from separate sessions. Latitude and '
                                          'Longitude are those of the first selected trackpoint. Start Time '
                                          'and End Time are the times of the first and last rows the query '
                                          'returns, including rows whose latitude or longitude is empty or '
                                          'zero, which are not drawn.',
                                 'paths': ('*/com.fitbit.FitbitMobile/databases/passive_stats.db*',),
                                 'output_types': 'standard',
                                 'artifact_icon': 'map'},
 'get_fitbit_wearos_hr': {'name': 'Fitbit - Heart Rate Stats (Wear OS)',
                          'description': 'Heart-rate stats (Wear OS)',
                          'author': '@AlexisBrignoni / @segumarc / Ganeshbs17, @AlexisBrignoni, Codex',
                          'creation_date': '2021-04-23',
                          'last_update_date': '2026-12-22',
                          'requirements': 'none',
                          'category': 'Health & Fitness',
                          'notes': 'HeartRateStatEntity.value is reported as stored under the header '
                                   "'Value'; the database does not record its unit, so it is not published "
                                   'as BPM. No sample_data is recorded for this artifact; its timestamps are '
                                   'read as Unix milliseconds without a tested sample, and the database of '
                                   'every Android user is read.',
                          'paths': ('*/com.fitbit.FitbitMobile/databases/passive_stats.db*',),
                          'output_types': 'standard',
                          'artifact_icon': 'heart'},
 'get_fitbit_wearos_pace': {'name': 'Fitbit - Live Pace (Wear OS)',
                            'description': 'LivePaceEntity rows (Wear OS)',
                            'author': '@AlexisBrignoni / @segumarc / Ganeshbs17, @AlexisBrignoni, Codex',
                            'creation_date': '2021-04-23',
                            'last_update_date': '2026-12-22',
                            'requirements': 'none',
                            'category': 'Health & Fitness',
                            'notes': 'LivePaceEntity.timeSeconds is decoded as a Unix epoch in seconds, '
                                     'following the column name; this decoding has not been checked against '
                                     'a sample database. LivePaceEntity.value is reported as stored; the '
                                     'database does not record its unit. No sample_data is recorded for this '
                                     'artifact, and the database of every Android user is read.',
                            'paths': ('*/com.fitbit.FitbitMobile/databases/passive_stats.db*',),
                            'output_types': 'standard',
                            'artifact_icon': 'activity'},
 'get_fitbit_wearos_sleep': {'name': 'Fitbit - Sleep (Wear OS)',
                             'description': 'Local sleep periods (Wear OS)',
                             'author': '@AlexisBrignoni / @segumarc / Ganeshbs17, @AlexisBrignoni, Codex',
                             'creation_date': '2021-04-23',
                             'last_update_date': '2026-12-22',
                             'requirements': 'none',
                             'category': 'Health & Fitness',
                             'notes': 'No sample_data is recorded for this artifact; its timestamps are read '
                                      'as Unix milliseconds without a tested sample, and the database of '
                                      'every Android user is read.',
                             'paths': ('*/com.fitbit.FitbitMobile/databases/passive_stats.db*',),
                             'output_types': 'standard',
                             'artifact_icon': 'moon'},
 'get_fitbit_wearos_azm': {'name': 'Fitbit - Active Zones (Wear OS)',
                           'description': 'PassiveAzmEntity rows (Wear OS)',
                           'author': '@AlexisBrignoni / @segumarc / Ganeshbs17, @AlexisBrignoni, Codex',
                           'creation_date': '2021-04-23',
                           'last_update_date': '2026-12-22',
                           'requirements': 'none',
                           'category': 'Health & Fitness',
                           'notes': "PassiveAzmEntity.value is reported as stored under the header 'Value'; "
                                    'the database does not record what it counts, so it is not published as '
                                    'points. No sample_data is recorded for this artifact; its timestamps '
                                    'are read as Unix milliseconds without a tested sample, and the database '
                                    'of every Android user is read.',
                           'paths': ('*/com.fitbit.FitbitMobile/databases/passive_stats.db*',),
                           'output_types': 'standard',
                           'artifact_icon': 'heart'},
 'get_fitbit_wearos_splits': {'name': 'Fitbit - Workout Splits (Wear OS)',
                              'description': 'Workout split metrics (Wear OS)',
                              'author': '@AlexisBrignoni / @segumarc / Ganeshbs17, @AlexisBrignoni, Codex',
                              'creation_date': '2021-04-23',
                              'last_update_date': '2026-12-22',
                              'requirements': 'none',
                              'category': 'Health & Fitness',
                              'notes': 'No sample_data is recorded for this artifact; its timestamps are '
                                       'read as Unix milliseconds without a tested sample, and the database '
                                       'of every Android user is read.',
                              'paths': ('*/com.fitbit.FitbitMobile/databases/passive_stats.db*',),
                              'output_types': 'standard',
                              'artifact_icon': 'activity'},
 'get_fitbit_wearos_opaque_hr': {'name': 'Fitbit - Opaque HR (Wear OS)',
                                 'description': 'OpaqueHeartRateEntity rows: baseHeartRate and confidence as '
                                                'stored (Wear OS)',
                                 'author': '@AlexisBrignoni / @segumarc / Ganeshbs17, @AlexisBrignoni, Codex',
                                 'creation_date': '2021-04-23',
                                 'last_update_date': '2026-12-22',
                                 'requirements': 'none',
                                 'category': 'Health & Fitness',
                                 'notes': 'No sample_data is recorded for this artifact; its timestamps are '
                                          'read as Unix milliseconds without a tested sample, and the '
                                          'database of every Android user is read.',
                                 'paths': ('*/com.fitbit.FitbitMobile/databases/passive_stats.db*',),
                                 'output_types': 'standard',
                                 'artifact_icon': 'heart'}}

import datetime
import json
import os
import re
import sqlite3
from collections import Counter

import pytz

from scripts.artifacts.storagePathViews import android_user, canonical_path, snapshot_key, \
    unique_files
from scripts.geo_utils import render_gps_track_png, build_track_kml
from scripts.ilapfuncs import artifact_processor, open_sqlite_db_readonly, check_in_embedded_media, \
    logfunc, null_absent_columns

_LINK_START = re.compile(r'/date/(\d{4}-\d\d-\d\d)/[^?]*?/time/(\d{1,2}:\d\d:\d\d)/')
_FEET_TO_METERS = 0.3048
_DAILY_GOALS = {'STEPS_GOAL': 0, 'DISTANCE_GOAL': 1, 'CALORIES_BURNED_GOAL': 2, 'FLOORS_GOAL': 3,
                'MINUTES_VERY_ACTIVE_GOAL': 4}


def _ms_to_utc(value):
    if not value:
        return ''
    try:
        return datetime.datetime.fromtimestamp(int(value) / 1000, datetime.timezone.utc)
    except (ValueError, OverflowError, OSError, TypeError):
        return ''


def _sec_to_utc(value):
    if not value:
        return ''
    try:
        return datetime.datetime.fromtimestamp(int(value), datetime.timezone.utc)
    except (ValueError, OverflowError, OSError, TypeError):
        return ''


def _iso_to_utc(value):
    # The newer sleep database stores ISO 8601 text with an offset and a zone name in brackets.
    try:
        moment = datetime.datetime.fromisoformat(str(value).split('[')[0])
        return moment.astimezone(datetime.timezone.utc) if moment.tzinfo else ''
    except (ValueError, OverflowError, OSError):
        return ''


def _day(value):
    # A date stored as a count of days since 1 January 1970.
    try:
        return (datetime.date(1970, 1, 1) + datetime.timedelta(days=int(value))).isoformat()
    except (ValueError, OverflowError, TypeError):
        return ''


def _local(value, zone):
    moment = _ms_to_utc(value)
    try:
        return moment.astimezone(zone) if moment and zone else None
    except (ValueError, OverflowError):
        return None


def _local_day(value, zone):
    # A date stored as the milliseconds of its midnight. Without a zone the UTC value is shown whole.
    moment = _local(value, zone)
    if moment:
        return moment.date().isoformat()
    moment = _ms_to_utc(value)
    return moment.strftime('%Y-%m-%d %H:%M:%S UTC') if moment else ''


def _shown(value):
    if isinstance(value, bytes):
        return value.decode('utf-8', 'replace')
    return '' if value is None else value


def _yes_no(value):
    return {1: 'Yes', 0: 'No'}.get(value, _shown(value))


def _rounded(value, factor=1.0):
    return round(value * factor, 2) if isinstance(value, (int, float)) else _shown(value)


def _read(path, query):
    db = open_sqlite_db_readonly(path)
    if db is None:
        return []
    rows = []
    try:
        for row in db.execute(null_absent_columns(path, query)):
            rows.append(tuple(row))
    except sqlite3.Error as error:
        # Rows read before the error are kept.
        logfunc(f'Fitbit: {os.path.basename(path)}: {error}')
    finally:
        db.close()
    return rows


def _path_user(context, path):
    """The Android user a database belongs to, that of the app's folder for a rollback snapshot."""
    relative = context.get_relative_path(path)
    snapshot = snapshot_key(relative)
    return snapshot.split('\x00')[1].split(':')[1] if snapshot else android_user(relative)


def _databases(context, name, sources):
    """[(path, Android user)] of every copy of a database, live copies before rollback snapshots."""
    found = [str(path) for path in unique_files(context, keep_differing_views=True)
             if str(path).replace('\\', '/').rsplit('/', 1)[-1] == name]
    found.sort(key=lambda path: snapshot_key(context.get_relative_path(path)) is not None)
    sources.extend(path for path in found if path not in sources)
    return [(path, _path_user(context, path)) for path in found]


def _app_folder(context, path):
    """The app folder a database is in, the same for every storage view but not for a snapshot."""
    return canonical_path(context.get_relative_path(path))[0].split('/databases/')[0]


def _user_rows(context, name, query, sources, zones=None):
    """{Android user: rows} of a query on every copy of a database, a row the copies share once.

    With zones, each row ends with the time zone of the profile kept beside its copy.
    """
    users = {}
    seen = {}
    for path, user in _databases(context, name, sources):
        kept, have, own = users.setdefault(user, []), seen.setdefault(user, Counter()), Counter()
        zone = () if zones is None else (zones.get(_app_folder(context, path)) or zones.get(user),)
        for row in _read(path, query):
            own[row] += 1
            if own[row] > have[row]:
                have[row] += 1
                kept.append(row + zone)
    return users


def _source_of(context, sources, name, user):
    """The path of a user's database among the ones read."""
    return next(path for path in sources if path.replace('\\', '/').rsplit('/', 1)[-1] == name
                and _path_user(context, path) == user)


def _all_rows(context, name, query, sources, zones=None):
    return [(user, row) for user, rows in _user_rows(context, name, query, sources, zones).items()
            for row in rows]


def _keep(store, key, value):
    """Keep the first value stored for a key. Live copies are read first, and an empty value is filled later."""
    if store.get(key) is None:
        store[key] = value


def _by_key(context, name, query, sources, key):
    """{(Android user, key(row)): row}, live copies first, a column one copy leaves empty filled from the next."""
    found = {}
    for user, row in _all_rows(context, name, query, sources):
        kept = found.get((user, key(row)), row)
        found[(user, key(row))] = tuple(new if old is None else old for old, new in zip(kept, row))
    return found


def _zones(context, sources):
    """{app folder or Android user: time zone} set in the account's profile."""
    zones = {}
    for path, user in _databases(context, 'fitbit-db', sources):
        for (name,) in _read(path, 'SELECT TIME_ZONE FROM PROFILE'):
            try:
                zone = pytz.timezone(name)
            except (pytz.UnknownTimeZoneError, AttributeError):
                continue
            zones.setdefault(_app_folder(context, path), zone)
            zones.setdefault(user, zone)
    return zones


def _route_media(source, coords, title, subtitle, base):
    route_map = ''
    png = render_gps_track_png(coords, title=title, subtitle=subtitle)
    if png:
        route_map = check_in_embedded_media(source, png, f'{base}.png', force_type='image/png',
                                            force_extension='png') or ''
    route_kml = ''
    kml = build_track_kml(coords, name=base)
    if kml:
        route_kml = check_in_embedded_media(source, kml, f'{base}.kml',
                                            force_type='application/vnd.google-earth.kml+xml',
                                            force_extension='kml') or ''
    return route_map, route_kml


def _heart_zones(stored):
    """'Fat Burn 105-128 bpm: 1 min' per zone, from the JSON of either database."""
    lines = []
    for text in stored:
        try:
            zones = json.loads(text) if text else []
        except (ValueError, TypeError):
            lines.append(str(_shown(text)))
            continue
        for zone in zones if isinstance(zones, list) else [zones]:
            if not isinstance(zone, dict):
                continue
            name = zone.get('name') or str(zone.get('type') or '')
            limits = f" {zone['min']}-{zone['max']} bpm" if 'min' in zone and 'max' in zone else ''
            lines.append(f"{name}{limits}: {zone.get('minutes', '')} min")
    return '\n'.join(lines)


def _activity_start(log_date, created, start_time, link, duration, session_start, zone):
    """(start, how it was found) of an ACTIVITY_LOG_ENTRY row.

    LOG_DATE is the start on some rows and the time the phone saved the record on others. The
    start's own local time of day is in START_TIME, and its local date and time are in the link
    the app keeps for the exercise's heart rate.
    """
    if session_start:
        return _ms_to_utc(session_start), 'GPS session'
    logged = _ms_to_utc(log_date)
    found = _LINK_START.search(link or '')
    started = None
    if found and zone:
        try:
            naive = datetime.datetime.strptime(' '.join(found.groups()), '%Y-%m-%d %H:%M:%S')
            started = zone.localize(naive).astimezone(datetime.timezone.utc)
        except (ValueError, OverflowError):
            pass
    if logged and zone:
        if started:
            off = (logged - started).total_seconds()
        else:
            clock, seen = _local(start_time, zone) if start_time else None, _local(log_date, zone)
            off = None
            if clock and seen:
                off = (seen.hour - clock.hour) * 3600 + (seen.minute - clock.minute) * 60 \
                    + seen.second - clock.second
        # A gap of whole quarter hours is the same clock reading in another time zone.
        if off is not None and abs((off + 450) % 900 - 450) < 2:
            return logged, 'Log date'
    if started:
        return started, 'Stored local date and time'
    # A record saved when the exercise ended is later than its start by at least its duration.
    if logged and created and duration and created - log_date >= duration * 1000:
        return logged, 'Log date, not checked'
    return '', 'Not established'


def _newer_activity(r, user):
    """The columns of Fitbit - Activity from a row of the newer database."""
    return (_ms_to_utc(r[1]), '', 'Newer database', _shown(r[2]), _shown(r[3]), _shown(r[4]), _shown(r[5]),
            _shown(r[6]), _shown(r[7]), _shown(r[8]), _shown(r[9]), '', '', _shown(r[10]), '', '',
            _heart_zones([r[11]]), _yes_no(r[12]), _shown(r[13]), str(r[0]), '', user)


@artifact_processor
def get_fitbit_activity(context):
    sources = []
    zones = _zones(context, sources)
    sessions = _by_key(context, 'exercise_db', 'SELECT UUID, START_TIME FROM EXERCISE_SESSION', sources,
                       lambda row: row[0])
    newer = _by_key(context, 'activity_database', '''SELECT id, startTime, activityName, type,
            duration, totalDuration, distance, steps, energyBurned, averageHeartRate, elevationGain,
            heartRateZones, hasGps, source FROM exercise
            LEFT JOIN exercise_details ON exercise_details.logId = exercise.id''', sources,
                    lambda row: str(row[0]))
    data_list = []
    used = set()
    for user, r in _all_rows(context, 'activity_db', '''SELECT LOG_DATE, TIME_CREATED, START_TIME,
            HEART_RATE_LINK, DETAILS_ID, SERVER_ID, NAME, LOG_TYPE, ACTIVE_DURATION, DURATION, DISTANCE,
            DISTANCE_UNIT, STEPS, CALORIES, CALORIES_ON_SERVER, AVERAGE_HEART_RATE, SPEED, PACE,
            ELEVATION_GAIN, VERY_ACTIVE_MINUTES, MODERATELY_ACTIVE_MINUTES, OUT_OF_RANGE_HEART_RATE_ZONE,
            FAT_BURN_HEART_RATE_ZONE, CARDIO_HEART_RATE_ZONE, PEAK_HEART_RATE_ZONE, HAS_GPS,
            SOURCE_NAME FROM ACTIVITY_LOG_ENTRY''', sources, zones):
        log_id = str(_shown(r[5]))
        new = newer.get((user, log_id))
        if new:
            used.add((user, log_id))
            start, basis = _ms_to_utc(new[1]), 'Newer database'
        else:
            start, basis = _activity_start(r[0], r[1], r[2], r[3], r[9], sessions.get((user, r[4]), (None, None))[1],
                                           r[-1])
        distance = _shown(r[10])
        if r[11] and r[11] != 'Kilometer':
            distance = f'{distance} {r[11]}'
        calories = r[13] if isinstance(r[13], (int, float)) and r[13] >= 0 else r[14]
        row = (start, _ms_to_utc(r[1]), basis, _shown(r[6]), _shown(r[7]), _shown(r[8]),
               _shown(r[9]), distance, _shown(r[12]), _shown(calories), _shown(r[15]),
               _rounded(r[16]), _rounded(r[17]), _shown(r[18]), _shown(r[19]), _shown(r[20]),
               _heart_zones(r[21:25]), _yes_no(r[25]), _shown(r[26]), log_id,
               _shown(r[4]), user)
        if new:
            # A value the older table does not hold is taken from the newer one.
            row = tuple(theirs if ours == '' else ours for ours, theirs in zip(row, _newer_activity(new, user)))
        data_list.append(row)
    data_list.extend(_newer_activity(r, user) for (user, log_id), r in newer.items() if (user, log_id) not in used)
    data_headers = (('Start Time', 'datetime'), ('Record Created', 'datetime'), 'Start Time Source', 'Name',
                    'Log Type', 'Active Duration (seconds)', 'Total Duration (seconds)', 'Distance (km)',
                    'Steps', 'Calories', 'Avg Heart Rate', 'Speed (km/h)', 'Pace (seconds per km)',
                    'Elevation Gain', 'Very Active Minutes', 'Moderately Active Minutes',
                    'Heart Rate Zones', 'Has GPS', 'Source Name', 'Log ID', 'Session ID',
                    'Android User')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def get_fitbit_device(context):
    sources = []
    data_list = [(_ms_to_utc(r[0]), *(_shown(value) for value in r[1:]), user)
                 for user, r in _all_rows(context, 'device_database', '''SELECT lastSyncTime, deviceName,
                     bleMacAddress, batteryPercent, deviceType FROM core_device''', sources)]
    data_headers = (('Last Synced Timestamp', 'datetime'), 'Device Name', 'Bluetooth MAC Address',
                    'Battery Percentage', 'Device Type', 'Android User')
    return data_headers, data_list, '\n'.join(sources)


def _gps_rows(context, sources):
    """GPS points of both databases, ordered by session and time.

    (user, time, label, latitude, longitude, accuracy in metres, altitude in metres, speed, session,
    database name).
    A newer point is left out when the older session of the same exercise has one for that second.
    """
    session_of = _by_key(context, 'activity_db', 'SELECT SERVER_ID, DETAILS_ID FROM ACTIVITY_LOG_ENTRY', sources,
                         lambda row: str(_shown(row[0])))
    points = []
    seen = set()
    for user, r in _all_rows(context, 'exercise_db', '''SELECT TIME, LABEL, LATITUDE, LONGITUDE, ACCURACY,
            ALTITUDE, SPEED, SESSION_ID FROM EXERCISE_EVENT''', sources):
        seen.add((user, r[7], (r[0] or 0) // 1000))
        points.append((user, r[0], r[1], r[2], r[3], _rounded(r[4], _FEET_TO_METERS), _rounded(r[5]),
                       _rounded(r[6]), r[7], 'exercise_db'))
    for user, r in _all_rows(context, 'activity_database', '''SELECT time, latitude, longitude, accuracy,
            elevation, speed, logId FROM exercise_track_point''', sources):
        session = session_of.get((user, str(r[6])), (None, None))[1] or str(r[6])
        if (user, session, (r[0] or 0) // 1000) not in seen:
            points.append((user, r[0], '', r[1], r[2], _rounded(r[3], 1000), _rounded(r[4], 1000),
                           _rounded(r[5]), session, 'activity_database'))
    return sorted(points, key=lambda p: (p[0], str(p[8]), p[1] or 0))


@artifact_processor
def get_fitbit_exercise(context):
    sources = []
    data_list = [(_ms_to_utc(p[1]), *(_shown(value) for value in p[2:9]), p[0])
                 for p in _gps_rows(context, sources)]
    data_headers = (('Timestamp', 'datetime'), 'Label', 'Latitude', 'Longitude', 'Accuracy (meters)',
                    'Altitude (meters)', 'Speed (km/h)', 'Session ID', 'Android User')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def get_fitbit_routes(context):
    sources = []
    sessions = {}
    for p in _gps_rows(context, sources):
        if p[3] and p[4]:
            sessions.setdefault((p[0], p[8]), []).append((p[3], p[4], p[1], p[9]))
    data_list = []
    for (user, session_id), pts in sessions.items():
        coords = [(p[0], p[1]) for p in pts]
        start = _ms_to_utc(pts[0][2])
        end = _ms_to_utc(pts[-1][2])
        title = f'Fitbit session {session_id}'
        subtitle = start.strftime('%Y-%m-%d %H:%M UTC') if start else ''
        route_map, route_kml = _route_media(
            _source_of(context, sources, pts[0][3], user), coords, title, subtitle, f'{session_id}_route')
        data_list.append((start, end, session_id, len(coords), coords[0][0], coords[0][1],
                          route_map, route_kml, user))
    data_headers = (('Start Time', 'datetime'), ('End Time', 'datetime'), 'Session ID', 'Points',
                    'Latitude', 'Longitude', ('Route Map', 'media'), ('Route KML', 'media'), 'Android User')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def get_fitbit_heart(context):
    sources = []
    zones = _zones(context, sources)
    days = {}
    for user, r in _all_rows(context, 'health-metrics-database',
                             'SELECT date, beatsPerMinute FROM resting_heart_rate', sources):
        if r[1]:
            days.setdefault((user, _day(r[0])), r[1])
    for user, r in _all_rows(context, 'heart_rate_db',
                             'SELECT DATE_TIME, RESTING_HEART_RATE FROM HEART_RATE_DAILY_SUMMARY', sources,
                             zones):
        if r[1]:
            days.setdefault((user, _local_day(r[0], r[-1])), r[1])
    data_list = [(day, rate, user) for (user, day), rate in sorted(days.items(), key=lambda item: item[0])]
    data_headers = ('Date', 'Resting Heart Rate', 'Android User')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def get_fitbit_heart_readings(context):
    sources = []
    data_list = [(_shown(r[0]).replace('T', ' '), _shown(r[1]), _shown(r[2]), user)
                 for user, r in _all_rows(context, 'health-metrics-database', '''SELECT time, beatsPerMinute,
                     resolution FROM heart_rate_metrics ORDER BY time''', sources)]
    data_headers = ('Local Time', 'Beats per Minute', 'Resolution', 'Android User')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def get_fitbit_heart_readings_older(context):
    sources = []
    readings = {}
    for name, table in (('fitbit-db', 'TIME_SERIES_OBJECT'), ('fibit-swap-db', 'SWAP_TIME_SERIES_OBJECT')):
        for user, row in _all_rows(context, name,
                                   f'SELECT DATE_TIME, VALUE FROM {table} WHERE OBJECT_TYPE = 18', sources):
            readings[(user, *row)] = None
    data_list = [(_ms_to_utc(moment), rate, user)
                 for user, moment, rate in sorted(readings, key=lambda r: (r[0], r[1] or 0))]
    data_headers = (('Timestamp', 'datetime'), 'Beats per Minute', 'Android User')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def get_fitbit_sleep_detail(context):
    sources = []
    data_list = []
    covered = set()
    for user, r in _all_rows(context, 'sleep-database',
                             'SELECT dateTime, duration, level, logId FROM sleep_stage', sources):
        covered.add((user, str(r[3])))
        data_list.append((_iso_to_utc(r[0]), _shown(r[1]), _shown(r[2]), str(r[3]), user))
    for user, r in _all_rows(context, 'sleep',
                             'SELECT DATE_TIME, SECONDS, LEVEL_STRING, LOG_ID FROM SLEEP_LEVEL_DATA', sources):
        if (user, str(r[3])) not in covered:
            data_list.append((_ms_to_utc(r[0]), _shown(r[1]), _shown(r[2]), str(r[3]), user))
    data_headers = (('Timestamp', 'datetime'), 'Seconds', 'Level', 'Log ID', 'Android User')
    return data_headers, data_list, '\n'.join(sources)


def _minutes(seconds):
    return round(seconds / 60, 1) if isinstance(seconds, (int, float)) else _shown(seconds)


@artifact_processor
def get_fitbit_sleep_summary(context):
    sources = []
    zones = _zones(context, sources)
    data_list = []
    covered = set()
    for user, r in _all_rows(context, 'sleep-database', '''SELECT startTime, endTime, dateOfSleep, type,
            isMainSleep, durationAsleep, durationAwake, durationToFallAsleep, durationAfterWakeup, logId
            FROM sleep_log''', sources):
        covered.add((user, str(r[9])))
        data_list.append((_iso_to_utc(r[0]), _iso_to_utc(r[1]), _day(r[2]), _shown(r[3]), _yes_no(r[4]),
                          *(_minutes(value) for value in r[5:9]), str(r[9]), user))
    for user, r in _all_rows(context, 'sleep', '''SELECT START_TIME, DURATION, DATE_OF_SLEEP, LOG_TYPE_STRING,
            IS_MAIN_SLEEP, MINUTES_ASLEEP, MINUTES_AWAKE, MINUTES_TO_FALL_ASLEEP, MINUTES_AFTER_WAKEUP, LOG_ID
            FROM SLEEP_LOG''', sources, zones):
        if (user, str(r[9])) in covered:
            continue
        end = _ms_to_utc(r[0] + r[1]) if r[0] and r[1] else ''
        data_list.append((_ms_to_utc(r[0]), end, _local_day(r[2], r[-1]), _shown(r[3]),
                          _yes_no(r[4]), *(_shown(value) for value in r[5:9]), str(r[9]), user))
    data_headers = (('Start Time', 'datetime'), ('End Time', 'datetime'), 'Date of Sleep', 'Type',
                    'Main Sleep', 'Minutes Asleep', 'Minutes Awake', 'Minutes to Fall Asleep',
                    'Minutes After Wakeup', 'Log ID', 'Android User')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def get_fitbit_friends(context):
    sources = []
    data_list = [(*(_shown(value) for value in r), user) for user, r in _all_rows(
        context, 'social_db', '''SELECT OWNING_USER_ID, ENCODED_ID, DISPLAY_NAME, AVATAR_URL, FRIEND, CHILD
            FROM FRIEND''', sources)]
    data_headers = ('Owning User ID', 'Encoded ID', 'Display Name', 'Avatar URL', 'Friend', 'Child',
                    'Android User')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def get_fitbit_user(context):
    sources = []
    zones = _zones(context, sources)
    data_list = []
    for user, r in _all_rows(context, 'user_profile_database', '''SELECT insertionTime, fullName, displayName,
            email, dateOfBirth, memberSince, gender, height, NULL, NULL, locale, country, NULL, NULL,
            phoneNumber, aboutMe, avatar, encodedId FROM UserProfile''', sources):
        data_list.append((_ms_to_utc(r[0]), *(_shown(v) for v in r[1:4]), _day(r[4]), _day(r[5]),
                          *(_shown(v) for v in r[6:]), 'user_profile_database', user))
    for user, r in _all_rows(context, 'fitbit-db', '''SELECT TIME_UPDATED, FULL_NAME, DISPLAY_NAME, EMAIL,
            DATE_OF_BIRTH, NULL, GENDER, HEIGHT, NULL, TIME_ZONE, LOCALE, COUNTRY, STATE, CITY,
            VERIFIED_PHONE_NUMBER, ABOUT_ME, PROFILE_PHOTO_LINK, ENCODED_ID FROM PROFILE''', sources):
        data_list.append((_ms_to_utc(r[0]), *(_shown(v) for v in r[1:4]), _local_day(r[4], pytz.utc), '',
                          *(_shown(v) for v in r[6:]), 'fitbit-db', user))
    for user, r in _all_rows(context, 'social_db', '''SELECT LAST_UPDATED, FULL_NAME, DISPLAY_NAME, NULL,
            DATE_OF_BIRTH, JOINED_DATE, GENDER, HEIGHT, WEIGHT, TIMEZONE, NULL, COUNTRY, STATE, CITY, NULL,
            ABOUT_ME, AVATAR_URL, ENCODED_ID FROM USER_PROFILE''', sources, zones):
        zone = r[-1]
        data_list.append((_ms_to_utc(r[0]), *(_shown(v) for v in r[1:4]), _local_day(r[4], zone),
                          _local_day(r[5], zone), *(_shown(v) for v in r[6:-1]), 'social_db', user))
    data_headers = (('Last Updated', 'datetime'), 'Full Name', 'Display Name', 'Email', 'Date of Birth',
                    'Joined Date', 'Gender', 'Height', 'Weight', 'Time Zone', 'Locale', 'Country', 'State',
                    'City', 'Phone Number', 'About Me', 'Avatar URL', 'User ID', 'Database', 'Android User')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def get_fitbit_steps(context):
    sources = []
    data_list = [(_ms_to_utc(r[0]), _ms_to_utc(r[3]), _ms_to_utc(r[4]), _shown(r[1]), _shown(r[2]), user)
                 for user, r in _all_rows(context, 'mobile_track_db', '''SELECT TIMESTAMP, STEPS_COUNT,
                     METS_COUNT, TIME_CREATED, TIME_UPDATED FROM PEDOMETER_MINUTE_DATA''', sources)]
    data_headers = (('Timestamp', 'datetime'), ('Time Created', 'datetime'), ('Time Updated', 'datetime'),
                    'Steps Count', 'Mets Count', 'Android User')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def get_fitbit_hourly_steps(context):
    sources = []
    hours = {}
    for user, r in _all_rows(context, 'activity_database',
                             'SELECT date, localTime, numberOfSteps FROM HourlyActivitySteps', sources):
        try:
            hour = f'{_day(r[0])} {int(r[1]) // 3600:02d}:{int(r[1]) % 3600 // 60:02d}'
        except (ValueError, TypeError):
            continue
        _keep(hours, (user, hour), r[2])
    for user, r in _all_rows(context, 'hourly_activity.db', 'SELECT date, time, steps FROM daily_steps',
                             sources):
        _keep(hours, (user, f'{_shown(r[0])} {str(_shown(r[1]))[:5]}'), r[2])
    data_list = [(hour, _shown(steps), user) for (user, hour), steps in sorted(hours.items(), key=lambda item: item[0])]
    data_headers = ('Date and Hour (as stored)', 'Steps', 'Android User')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def get_fitbit_daily_totals(context):
    sources = []
    zones = _zones(context, sources)
    days = {}
    for index, (table, column) in enumerate((('StepsPerDay', 'value'), ('DistancePerDay', 'kilometers'),
                                             ('CaloriesPerDay', 'energy'), ('FloorsPerDay', 'value'))):
        for user, r in _all_rows(context, 'activity_database', f'SELECT date, {column} FROM {table}', sources):
            _keep(days.setdefault((user, _day(r[0])), {}), index, r[1])
    for user, r in _all_rows(context, 'fitbit-db', '''SELECT START_DATE, GOAL_TYPE, RESULT, TARGET FROM GOAL''',
                             sources, zones):
        if r[1] not in _DAILY_GOALS:
            continue
        day = days.setdefault((user, _local_day(r[0], r[-1])), {})
        index = _DAILY_GOALS[r[1]]
        _keep(day, index, r[2] if (r[2] or 0) > 0 else None)
        if index == 0:
            _keep(day, 5, r[3])
    data_list = [(day, *(_rounded(values.get(index)) for index in range(6)), user)
                 for (user, day), values in sorted(days.items(), key=lambda item: item[0])
                 if any(values.get(index) is not None for index in range(5))]
    data_headers = ('Date', 'Steps', 'Distance (km)', 'Calories Burned', 'Floors', 'Very Active Minutes',
                    'Step Goal', 'Android User')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def get_fitbit_watch_notifications(context):
    sources = []
    data_list = []
    for user, (app_id, stored) in _all_rows(context, 'device_notification.db',
                                            'SELECT app_id, data FROM notification ORDER BY id', sources):
        try:
            sent = json.loads(_shown(stored))
        except ValueError:
            sent = None
        if not isinstance(sent, dict):
            data_list.append(('', '', '', '', _shown(stored), '', _shown(app_id), user))
            continue
        data_list.append((_ms_to_utc(sent.get('timestamp')), *(_shown(sent.get(key)) for key in
                          ('appName', 'title', 'subtitle', 'message', 'notificationType')),
                          _shown(app_id), user))
    data_headers = (('Posted', 'datetime'), 'App Name', 'Title', 'Subtitle', 'Message', 'Type', 'App ID',
                    'Android User')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def get_fitbit_wearos_profile(context):
    sources = []
    # memberSince, the eighth selected column, leads the row; dateOfBirth follows it.
    data_list = [(r[7], r[4], *r[:4], *r[5:7], r[8], user) for user, r in _all_rows(
        context, 'user.db', '''SELECT fullName, displayName, email, gender, dateOfBirth, height, weight,
            memberSince, userId FROM FitbitProfileEntity''', sources)]
    data_headers = ('Member Since', 'DOB', 'Full Name', 'Display Name', 'Email', 'Gender', 'Height',
                    'Weight', 'User ID', 'Android User')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def get_fitbit_wearos_activity(context):
    sources = []
    data_list = [(_ms_to_utc(r[0]), *r[1:], user) for user, r in _all_rows(
        context, 'user.db', '''SELECT startTime, name, duration, duration/60000, distance, distanceUnit,
            steps, calories, averageHeartRate, elevationGain, activeZoneMinutes, logId
            FROM ActivityExerciseEntity ORDER BY startTime DESC''', sources)]
    data_headers = (('Start Time', 'datetime'), 'Activity Name', 'Duration (as stored)', 'Duration / 60000',
                    'Distance', 'Unit',
                    'Steps', 'Calories', 'Avg HR', 'Elevation', 'AZM', 'Log ID', 'Android User')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def get_fitbit_wearos_daily(context):
    sources = []
    data_list = [(*r, user) for user, r in _all_rows(
        context, 'user.db', '''SELECT date, totalMinutesMoving, totalMinutesSedentary, longestDuration,
            longestStart FROM SedentaryDataEntity ORDER BY date DESC''', sources)]
    data_headers = ('Date', 'Total Moving Mins', 'Total Sedentary Mins',
                    'Longest Sedentary Duration (as stored)', 'Longest Sedentary Start Time', 'Android User')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def get_fitbit_wearos_hourly(context):
    sources = []
    data_list = []
    for user, r in _all_rows(context, 'user.db',
                             'SELECT date, hourlyData FROM SedentaryDataEntity ORDER BY date DESC', sources):
        if not r[1]:
            continue
        try:
            entries = json.loads(r[1]).get('hourlyData', [])
        except (ValueError, TypeError, AttributeError):
            continue
        for entry in entries:
            time_str = entry.get('dateTime', '')
            data_list.append((f'{r[0]} {time_str}', r[0], time_str, entry.get('steps', '0'), user))
    data_headers = ('Full Timestamp', 'Date', 'Time', 'Steps', 'Android User')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def get_fitbit_wearos_sleep_logs(context):
    sources = []
    data_list = [(_ms_to_utc(r[0]), _ms_to_utc(r[1]), *r[2:], user) for user, r in _all_rows(
        context, 'user.db', '''SELECT startTime, endTime, dateOfSleep, minutesAsleep, minutesAwake,
            minutesToFallAsleep, minutesAfterWakeup, type, isMainSleep FROM FitbitSleepDateEntity
            ORDER BY startTime DESC''', sources)]
    data_headers = (('Sleep Start', 'datetime'), ('Sleep End', 'datetime'), 'Date of Sleep',
                    'Mins Asleep', 'Mins Awake', 'Time to Fall Asleep', 'Time After Wakeup', 'Type',
                    'Is Main Sleep', 'Android User')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def get_fitbit_wearos_workouts(context):
    sources = []
    data_list = [(_ms_to_utc(r[0]), *r[1:], user) for user, r in _all_rows(
        context, 'passive_stats.db', '''SELECT time, sessionId, exerciseTypeId, totalDistanceMm/1000000.0,
            steps, caloriesBurned, avgHeartRate, elevationGainFt FROM ExerciseSummaryEntity
            ORDER BY time DESC''', sources)]
    data_headers = (('Time', 'datetime'), 'Session ID', 'Activity Type ID', 'Distance (km)',
                    'Steps', 'Calories', 'Avg HR', 'Elevation (ft)', 'Android User')
    return data_headers, data_list, '\n'.join(sources)


_WEAROS_GPS = '''SELECT time, latitude, longitude, altitude, speed, bearing, estimatedPositionError
    FROM ExerciseGpsEntity ORDER BY time ASC'''


@artifact_processor
def get_fitbit_wearos_gps(context):
    sources = []
    data_list = [(_ms_to_utc(r[0]), r[1], r[2], r[3], r[4], r[6], user)
                 for user, r in _all_rows(context, 'passive_stats.db', _WEAROS_GPS, sources)]
    data_headers = (('Timestamp', 'datetime'), 'Latitude', 'Longitude', 'Altitude', 'Speed',
                    'Est. Error', 'Android User')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def get_fitbit_wearos_gps_route(context):
    sources = []
    data_list = []
    for user, rows in _user_rows(context, 'passive_stats.db', _WEAROS_GPS, sources).items():
        rows = sorted(rows, key=lambda r: r[0] or 0)
        coords = [(r[1], r[2]) for r in rows if r[1] and r[2]]
        if not coords:
            continue
        start = _ms_to_utc(rows[0][0])
        end = _ms_to_utc(rows[-1][0])
        subtitle = start.strftime('%Y-%m-%d %H:%M UTC') if start else ''
        route_map, route_kml = _route_media(
            _source_of(context, sources, 'passive_stats.db', user), coords, 'Fitbit Wear OS GPS route', subtitle,
            f'wearos_gps_route_{user}')
        data_list.append((start, end, len(coords), coords[0][0], coords[0][1], route_map, route_kml, user))
    data_headers = (('Start Time', 'datetime'), ('End Time', 'datetime'), 'Points', 'Latitude',
                    'Longitude', ('Route Map', 'media'), ('Route KML', 'media'), 'Android User')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def get_fitbit_wearos_hr(context):
    sources = []
    data_list = [(_ms_to_utc(r[0]), _ms_to_utc(r[1]), r[2], r[3], user) for user, r in _all_rows(
        context, 'passive_stats.db',
        'SELECT startTime, endTime, value, accuracy FROM HeartRateStatEntity ORDER BY startTime DESC', sources)]
    data_headers = (('Start Time', 'datetime'), ('End Time', 'datetime'), 'Value', 'Accuracy',
                    'Android User')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def get_fitbit_wearos_pace(context):
    sources = []
    # decoded per the column name (timeSeconds), not as milliseconds
    data_list = [(_sec_to_utc(r[0]), r[1], r[2], r[3], user) for user, r in _all_rows(
        context, 'passive_stats.db',
        'SELECT timeSeconds, sessionId, statType, value FROM LivePaceEntity ORDER BY timeSeconds DESC', sources)]
    data_headers = (('Timestamp', 'datetime'), 'Session ID', 'Stat Type', 'Value', 'Android User')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def get_fitbit_wearos_sleep(context):
    sources = []
    data_list = [(_ms_to_utc(r[0]), _ms_to_utc(r[1]), r[2], user) for user, r in _all_rows(
        context, 'passive_stats.db', '''SELECT sleepStartTime, sleepEndTime,
            (sleepEndTime-sleepStartTime)/1000/60 FROM LocalSleepPeriodsEntity
            ORDER BY sleepStartTime DESC''', sources)]
    data_headers = (('Sleep Start', 'datetime'), ('Sleep End', 'datetime'), 'Duration (min)', 'Android User')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def get_fitbit_wearos_azm(context):
    sources = []
    data_list = [(_ms_to_utc(r[0]), _ms_to_utc(r[1]), r[2], r[3], r[4], user) for user, r in _all_rows(
        context, 'passive_stats.db', '''SELECT startTime, endTime, activeZone, value, lastBpm
            FROM PassiveAzmEntity ORDER BY startTime DESC''', sources)]
    data_headers = (('Start Time', 'datetime'), ('End Time', 'datetime'), 'Zone ID', 'Value', 'Last BPM',
                    'Android User')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def get_fitbit_wearos_splits(context):
    sources = []
    data_list = [(_ms_to_utc(r[0]), *r[1:], user) for user, r in _all_rows(
        context, 'passive_stats.db', '''SELECT time, sessionId, avgPaceMilliSecPerKm/1000/60.0, avgHeartRate,
            steps, caloriesBurned FROM ExerciseSplitAnnotationEntity ORDER BY time ASC''', sources)]
    data_headers = (('Split Time', 'datetime'), 'Session ID', 'Avg Pace (Min/Km)', 'Avg HR', 'Steps',
                    'Calories', 'Android User')
    return data_headers, data_list, '\n'.join(sources)


@artifact_processor
def get_fitbit_wearos_opaque_hr(context):
    sources = []
    data_list = [(_ms_to_utc(r[0]), r[1], r[2], user) for user, r in _all_rows(
        context, 'passive_stats.db',
        'SELECT timestamp, baseHeartRate, confidence FROM OpaqueHeartRateEntity ORDER BY timestamp DESC', sources)]
    data_headers = (('Timestamp', 'datetime'), 'Base HR', 'Confidence', 'Android User')
    return data_headers, data_list, '\n'.join(sources)
