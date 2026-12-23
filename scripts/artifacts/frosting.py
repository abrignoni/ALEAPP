__artifacts_v2__ = {
    "frosting": {
        "name": "App Updates (Frosting.db)",
        "description": "Rows of the frosting table in the Play Store's frosting.db: package name, APK path and the last_updated value read as Unix milliseconds. On five extractions tested against the system packages.xml, last_updated matched the package's update time (ut) on 1,728 of 1,729 packages present in both stores.",
        "author": "Kevin Pagano (@stark4n6)",
        "creation_date": "2022-07-28",
        "last_update_date": "2026-12-23",
        "requirements": "none",
        "category": "Installed Apps",
        "notes": "Every frosting.db found is read once per Android user, and Android User names the user "
                 "whose app folder holds it. Taking the first match instead reported 376 rows on a "
                 "One UI 8 (Android 16) extraction whose Secure Folder user's copy sorted first, "
                 "against 494 in the owner's copy."
                 " On four other Android 16 extractions the owner's copy held 606, 494, 740 and 559 rows and the Secure Folder user's copy, present on three of them, 376, 458 and 373; Android User held one value (0) on every row of the extraction that has one user. On the corpus images in sample_data that hold a second Android user's database, the row count equals the sum of the rows in each user's table, counted without ALEAPP."
                 " On five tested extractions (pixel7a_a14, hc_pixel8pro_a16, hickman_a13, pixel3_a11, pixel3_a12) last_updated, as stored in milliseconds, equalled the package's update time (ut) in the system packages.xml on 1,728 of 1,729 packages present in both stores: 841 of 842 that carried a specific update time matched, 821 others held the same 2009-01-01 default in both, and 66 were zero in both. On the two images whose packages.xml also records an install time (it) that differs from ut (102 packages), last_updated matched ut on all of them and the it attribute on none, so on these images last_updated tracks the recorded update time and not the first install. The one exception was a system package whose frosting time was earlier than its packages.xml update time.",
        "paths": ('*/com.android.vending/databases/frosting.db*',),
        "output_types": "standard",
        "artifact_icon": "package",
        "sample_data": {
            "anne_a15": "Android 15 | com.android.vending vc 84801930 | 555 rows",
            "galaxys10_a10": "Android 10 | com.android.vending vc 82481710 | 445 rows",
            "hc_pixel8pro_a16": "Android 16 | com.android.vending vc 85180930 | 428 rows",
            "hickman_a13": "Android 13 | com.android.vending vc 83340910 | 357 rows",
            "pixel3_a11": "Android 11 | com.android.vending vc 82211810 | 335 rows",
            "pixel3_a12": "Android 12 | com.android.vending vc 82831610 | 324 rows",
            "kevin_pocox7_a15": "Android 15 | com.android.vending vc 84812830 | 464 rows",
            "pixel7a_a14": "Android 14 | com.android.vending vc 84191730 | 407 rows",
            "samsunga53_a14": "Android 14 | com.android.vending vc 84913330 | 527 rows",
            "samsungs20_a13": "Android 13 | com.android.vending vc 84962330 | 869 rows",
            "sharon_a14": "Android 14 | com.android.vending vc 84222730 | 541 rows",
            "russell_pixel6a_a13": "Android 13 | com.android.vending vc 83631220 | 642 rows",
            "userb2_a13": "Android 13 | com.android.vending vc 84371930 | 333 rows",
            "cookbook_a11": "Android 11 | com.android.vending | 874 rows",
            "russell_a14": "Android 14 | com.android.vending | 742 rows",
        },
    }
}

    

from scripts.artifacts.storagePathViews import user_files
from scripts.ilapfuncs import artifact_processor, get_sqlite_db_records

@artifact_processor
def frosting(context):
    data_list = []
    sources = []

    query = '''
    select
    case last_updated
        when 0 then ''
        else datetime(last_updated/1000,'unixepoch')
    end	as "Last Updated",
    pk,
    apk_path
    from frosting
    '''

    for source_path, user in user_files(context, "frosting.db"):
        sources.append(source_path)
        for record in get_sqlite_db_records(source_path, query):
            data_list.append((record[0], record[1], record[2], user))

    data_headers = (('Last Updated Timestamp','datetime'),'App Package Name','APK Path','Android User')
    return data_headers, data_list, '\n'.join(sources)
