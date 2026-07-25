import os, sys

with open('ogc2026/baseline/sequence_packer.py', 'r') as f:
    content = f.read()

content = content.replace(
'''        self._sub_dd_lookup = {}
        for blk in self.blocks_data:
            sub_dds = blk.get("sub_block_due_dates")
            if sub_dds is not None:
                self._sub_dd_lookup[blk["id"]] = sub_dds''',
'''        self._sub_dd_lookup = {}
        for block_id, blk in enumerate(self.blocks_data):
            sub_dds = blk.get("sub_block_due_dates")
            if sub_dds is not None:
                self._sub_dd_lookup[block_id] = sub_dds'''
)

content = content.replace(
'''            sub_dds = self._sub_dd_lookup.get(blk["id"])''',
'''            sub_dds = self._sub_dd_lookup.get(block_id)'''
)

with open('ogc2026/baseline/sequence_packer.py', 'w') as f:
    f.write(content)
print('Patched sequence_packer.py successfully')
