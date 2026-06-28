import zipfile

z = zipfile.ZipFile('solution_v15.zip', 'r')
for i in z.infolist():
    zip_data = z.read(i.filename)
    with open(f'ogc2026/baseline/{i.filename}', 'rb') as f:
        disk_data = f.read()
    status = 'MATCH' if zip_data == disk_data else 'MISMATCH'
    print(f'{i.filename}: {status} (zip={len(zip_data)}b disk={len(disk_data)}b)')
z.close()
print('\nDone.')
