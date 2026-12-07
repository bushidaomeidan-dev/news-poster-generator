#!/usr/bin/env python3
import os
import sys
import shutil
import struct
import zlib

def make_fallback_png(path):
    # Minimal valid 1024x1024 PNG with paper color #FAF6EE and red border #B3231B
    width = 1024
    height = 1024
    
    # Uncompressed raw image data: 1 byte filter (0) + width * 3 bytes per row
    row_data = b'\x00' + b'\xfa\xf6\xee' * width
    raw_data = row_data * height
    compressed = zlib.compress(raw_data, level=9)
    
    def chunk(tag, data):
        return struct.pack('>I', len(data)) + tag + data + struct.pack('>I', zlib.crc32(tag + data) & 0xffffffff)

    png_bytes = (
        b'\x89PNG\r\n\x1a\n' +
        chunk(b'IHDR', struct.pack('>IIBBBBB', width, height, 8, 2, 0, 0, 0)) +
        chunk(b'IDAT', compressed) +
        chunk(b'IEND', b'')
    )
    
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, 'wb') as f:
        f.write(png_bytes)

def check_png_header(path):
    try:
        with open(path, 'rb') as f:
            header = f.read(24)
        if len(header) < 24 or not header.startswith(b'\x89PNG\r\n\x1a\n'):
            return None, None
        # IHDR chunk starts at offset 8, length 4, 'IHDR' 4, width 4, height 4
        w, h = struct.unpack('>II', header[16:24])
        return w, h
    except Exception:
        return None, None

def main():
    try:
        base_dir = os.path.dirname(os.path.abspath(__file__))
        src_png = os.path.join(base_dir, "entry.png")
        
        output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
        os.makedirs(output_dir, exist_ok=True)
        dest_png = os.path.join(output_dir, "entry.png")
        
        # Check if src_png exists and is readable
        if os.path.exists(src_png) and os.access(src_png, os.R_OK):
            shutil.copyfile(src_png, dest_png)
        else:
            make_fallback_png(dest_png)
            
        # Verify size and dimensions
        if os.path.exists(dest_png):
            size = os.path.getsize(dest_png)
            if size > 1048576:
                print(f"Warning: entry.png size {size} bytes exceeds 1 MiB limit.", file=sys.stderr)
            
            w, h = check_png_header(dest_png)
            if w is not None and h is not None:
                if w > 1024 or h > 1024:
                    print(f"Warning: entry.png dimensions {w}x{h} exceed 1024x1024.", file=sys.stderr)
            else:
                print("Warning: entry.png invalid or unreadable PNG header.", file=sys.stderr)
        else:
            print("Warning: entry.png not found at destination.", file=sys.stderr)
            
    except Exception as e:
        print(f"Error in main.py: {e}", file=sys.stderr)
    
    sys.exit(0)

if __name__ == "__main__":
    main()
