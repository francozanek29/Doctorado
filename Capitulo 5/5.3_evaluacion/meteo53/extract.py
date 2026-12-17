import ctypes as c, pathlib
L=c.CDLL('libarchive.so.13');P=c.c_void_p;I=c.c_int;S=c.c_char_p
for name,ret,args in [('archive_read_new',P,[]),('archive_read_support_filter_all',I,[P]),('archive_read_support_format_all',I,[P]),('archive_read_open_filename',I,[P,S,c.c_size_t]),('archive_read_next_header',I,[P,c.POINTER(P)]),('archive_entry_pathname',S,[P]),('archive_read_data',c.c_ssize_t,[P,P,c.c_size_t]),('archive_error_string',S,[P]),('archive_read_free',I,[P])]:
 f=getattr(L,name);f.restype=ret;f.argtypes=args
base=pathlib.Path(__file__).resolve().parent; p=L.archive_read_new();L.archive_read_support_filter_all(p);L.archive_read_support_format_all(p); assert L.archive_read_open_filename(p,str(base.parent/'smn_datos_meteorologicos_1991_2020(1).rar').encode(),10240)==0
ent=P();buf=c.create_string_buffer(1024*1024)
while L.archive_read_next_header(p,c.byref(ent))==0:
 name=L.archive_entry_pathname(ent).decode(); print(name,flush=True)
 with open(base/name,'wb') as f:
  while True:
   n=L.archive_read_data(p,buf,len(buf));
   if n<0:raise RuntimeError(L.archive_error_string(p))
   if n==0:break
   f.write(buf.raw[:n])
L.archive_read_free(p)
