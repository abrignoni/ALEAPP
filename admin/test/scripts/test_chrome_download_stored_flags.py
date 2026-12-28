"""Actual downloads tables retain storage types, repeats and effective WAL rows."""
import datetime
import email.utils
import pathlib
import shutil
import sqlite3
import sys
import tempfile
import unittest
from types import SimpleNamespace
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[3]))
from scripts.artifacts import chrome

VALUES=[None,0,1,2,3,4,23,50,-1,999,'0','1','','unknown',0.0,1.0,0.5,b'',b'\x00\xff']


def fixture(root,wal=False,optional=True,affinity=''):
    path=root/'data/data/com.android.chrome/app_chrome/Default/History';path.parent.mkdir(parents=True,exist_ok=True)
    db=sqlite3.connect(path)
    if wal:db.execute('pragma journal_mode=WAL');db.execute('pragma wal_autocheckpoint=0')
    cols=['id','start_time','end_time']+(['last_access_time','tab_url'] if optional else [])+['target_path','state '+affinity,'danger_type '+affinity,'interrupt_reason '+affinity,'opened','received_bytes','total_bytes']+(['etag','last_modified'] if optional else [])
    db.execute('create table downloads('+','.join(cols)+')');db.commit()
    if wal:db.execute('pragma wal_checkpoint(truncate)')
    for i,value in enumerate(VALUES+[VALUES[3]]):
        if i==len(VALUES):i=3
        row=[i,13344473600000000,13344473601000000]+([0,'https://tab/'+str(i)] if optional else [])+['/stored/'+str(i),value,value,value,[0,1,None,7][i%4],i,i+100]+(['"etag-'+str(i)+'"' if i%2 else '','Mon, 0'+str(i%10)+' Jan 2024 00:00:00 GMT' if i%3 else None] if optional else [])
        db.execute('insert into downloads values('+','.join('?' for _ in row)+')',row)
    db.commit()
    if not wal:db.close();db=None
    return path,db


def context(root,paths):
    return SimpleNamespace(get_files_found=lambda:[str(p) for p in paths],get_relative_path=lambda p:str(pathlib.Path(p).relative_to(root)))


def timestamp(value):
    return '' if value in (None,0,'') else datetime.datetime(1601,1,1,tzinfo=datetime.timezone.utc)+datetime.timedelta(microseconds=int(value))


def http_date(value):
    if not isinstance(value,str) or not value.endswith(' GMT'):return ''
    try:return email.utils.parsedate_to_datetime(value).astimezone(datetime.timezone.utc)
    except ValueError:return ''


def oracle(path):
    db=sqlite3.connect('file:'+str(path)+'?mode=ro',uri=True)
    columns={r[1] for r in db.execute('pragma table_info(downloads)')}
    last='last_access_time' if 'last_access_time' in columns else "''"
    tab='tab_url' if 'tab_url' in columns else "''"
    etag='etag' if 'etag' in columns else "''"
    modified='last_modified' if 'last_modified' in columns else "''"
    rows=db.execute(f"select start_time,end_time,{last},{tab},target_path,state,danger_type,interrupt_reason,CASE opened WHEN 0 THEN '' WHEN 1 THEN 'Yes' END,received_bytes,total_bytes,{etag},{modified} from downloads").fetchall();db.close()
    return [(timestamp(r[0]),timestamp(r[1]),timestamp(r[2]),http_date(r[12]))+('',r[3],'',r[4],'')+r[5:11]+(r[11] or '',r[12] or '','Chrome','0') for r in rows]


class DownloadStoredFlagsTest(unittest.TestCase):
    def test_storage_classes_optional_columns_and_repeats(self):
        with tempfile.TemporaryDirectory() as directory:
            root=pathlib.Path(directory)
            for i,(optional,affinity) in enumerate([(True,''),(False,'INTEGER')]):
                path,_=fixture(root/str(i),optional=optional,affinity=affinity)
                _,rows,source=chrome.get_chromeDownloads.__wrapped__(context(root,[path]))
                expected=oracle(path);self.assertEqual(rows,expected);self.assertEqual(len(rows),20);self.assertEqual(source,str(path))
                self.assertEqual([[type(v) for v in r] for r in rows],[[type(v) for v in r] for r in expected])
                self.assertEqual(rows[0][9:12],(None,None,None));self.assertEqual(rows[1][9:12],(0,0,0));self.assertEqual(rows[-1],rows[3])
                if not optional:self.assertEqual(rows[0][2:7],('','','','',''));self.assertEqual({r[15:17] for r in rows},{('','')})
                else:self.assertEqual(rows[1][15:17],('"etag-1"','Mon, 01 Jan 2024 00:00:00 GMT'));self.assertEqual(rows[1][3],datetime.datetime(2024,1,1,tzinfo=datetime.timezone.utc));self.assertEqual(rows[0][15:17],('',''));self.assertEqual(rows[0][3],'')

    def test_actual_wal_effective_state_from_separate_copies(self):
        with tempfile.TemporaryDirectory() as directory:
            root=pathlib.Path(directory);path,db=fixture(root/'writer',wal=True)
            try:
                self.assertGreater(pathlib.Path(str(path)+'-wal').stat().st_size,32)
                derived=root/'working';shutil.copytree(root/'writer',derived)
                target=derived/path.relative_to(root/'writer')
                _,rows,_=chrome.get_chromeDownloads.__wrapped__(context(derived,[pathlib.Path(str(target)+'-wal'),target]))
                self.assertEqual(rows,oracle(target));self.assertEqual(len(rows),20)
                mainonly=root/'mainonly';shutil.copyfile(path,mainonly)
                conn=sqlite3.connect(mainonly);self.assertEqual(conn.execute('select count(*) from downloads').fetchone()[0],0);conn.close()
            finally:db.close()

    def test_source_url_chain_referrer_and_type(self):
        with tempfile.TemporaryDirectory() as directory:
            root=pathlib.Path(directory);path=root/'data/user/10/com.sec.android.app.sbrowser/app_sbrowser/Default/History';path.parent.mkdir(parents=True)
            db=sqlite3.connect(path)
            db.execute('create table downloads(id integer primary key,start_time,end_time,target_path,state,danger_type,interrupt_reason,opened,received_bytes,total_bytes,referrer,mime_type)')
            db.execute('create table downloads_url_chains(id,chain_index,url)')
            for number in (1,2):db.execute("insert into downloads values(?,13344473600000000,0,'',1,0,0,0,1,1,'https://page/','image/png')",(number,))
            db.executemany('insert into downloads_url_chains values(?,?,?)',[(1,1,'https://file/b'),(1,0,'https://file/a')]);db.commit();db.close()
            headers,rows,_=chrome.get_chromeDownloads.__wrapped__(context(root,[path]))
            names=[h[0] if isinstance(h,tuple) else h for h in headers]
            self.assertTrue(all(len(r)==len(names) for r in rows))
            found=[dict(zip(names,r)) for r in rows]
            self.assertEqual([r['Source URL Chain'] for r in found],['https://file/a -> https://file/b',''])
            self.assertEqual({(r['Tab URL'],r['Referrer'],r['MIME Type'],r['Browser Name'],r['Android User']) for r in found},{('','https://page/','image/png','Samsung Internet','10')})


if __name__=='__main__':unittest.main()
