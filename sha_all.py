import hashlib
import sys
import os
import argparse

def calculate_sha(file_path, sha_type='sha256'):
    """
    Calculate SHA hash of a file with specified SHA type.
    
    Args:
        file_path (str): Path to the file
        sha_type (str): Type of SHA algorithm
    
    Returns:
        str: Hexadecimal hash value or None if error
    """
    # Map of supported SHA algorithms and their bit lengths
    sha_algorithms = {
        'sha1': (hashlib.sha1, 160),
        'sha224': (hashlib.sha224, 224),
        'sha256': (hashlib.sha256, 256),
        'sha384': (hashlib.sha384, 384),
        'sha512': (hashlib.sha512, 512),
        'sha3_224': (hashlib.sha3_224, 224),
        'sha3_256': (hashlib.sha3_256, 256),
        'sha3_384': (hashlib.sha3_384, 384),
        'sha3_512': (hashlib.sha3_512, 512),
        'blake2b': (hashlib.blake2b, 512),
        'blake2s': (hashlib.blake2s, 256)
    }
    
    # Validate SHA type
    if sha_type.lower() not in sha_algorithms:
        print(f"Error: Unsupported SHA algorithm '{sha_type}'")
        print(f"Supported algorithms: {', '.join(sha_algorithms.keys())}")
        return None
    
    # Get hash function and bit length
    hash_func, bit_length = sha_algorithms[sha_type.lower()]
    
    try:
        # Create hash object
        hash_obj = hash_func()
        
        # Read and hash the file
        with open(file_path, 'rb') as f:
            chunk_size = 65536  # 64KB chunks
            while chunk := f.read(chunk_size):
                hash_obj.update(chunk)
        
        hash_value = hash_obj.hexdigest()
        return hash_value, bit_length
        
    except FileNotFoundError:
        print(f"Error: File '{file_path}' not found.")
        return None
    except PermissionError:
        print(f"Error: Permission denied to read '{file_path}'.")
        return None
    except Exception as e:
        print(f"Error reading file: {e}")
        return None

def verify_signature(file_path, signature, sha_type='sha256'):
    """
    Verify if a file's SHA hash matches the given signature.
    
    Args:
        file_path (str): Path to the file
        signature (str): Expected SHA signature (hex string)
        sha_type (str): Type of SHA algorithm to use
    
    Returns:
        tuple: (bool, str, str) - (match status, calculated_hash, message)
    """
    result = calculate_sha(file_path, sha_type)
    
    if result is None:
        return False, None, f"Failed to calculate {sha_type} hash"
    
    calculated_hash, bit_length = result
    expected_signature = signature.lower().strip()
    
    # Clean the calculated hash (remove spaces, colons, etc.)
    clean_calculated = calculated_hash.lower().replace(':', '').replace(' ', '')
    
    if clean_calculated == expected_signature:
        return True, calculated_hash, f"✓ Signature VERIFIED with {sha_type.upper()} ({bit_length}-bit)"
    else:
        return False, calculated_hash, f"✗ Signature MISMATCH with {sha_type.upper()} ({bit_length}-bit)"

def display_all_hashes(file_path):
    """Calculate and display all supported SHA hashes for a file."""
    print(f"\n{'='*80}")
    print(f"Calculating ALL SHA hashes for: {file_path}")
    print(f"File size: {os.path.getsize(file_path):,} bytes")
    print(f"{'='*80}\n")
    
    # All supported algorithms
    algorithms = [
        ('SHA-1', 'sha1'),
        ('SHA-224', 'sha224'),
        ('SHA-256', 'sha256'),
        ('SHA-384', 'sha384'),
        ('SHA-512', 'sha512'),
        ('SHA3-224', 'sha3_224'),
        ('SHA3-256', 'sha3_256'),
        ('SHA3-384', 'sha3_384'),
        ('SHA3-512', 'sha3_512'),
        ('BLAKE2b', 'blake2b'),
        ('BLAKE2s', 'blake2s')
    ]
    
    results = {}
    for display_name, algo_name in algorithms:
        result = calculate_sha(file_path, algo_name)
        if result:
            hash_value, bit_length = result
            results[display_name] = (hash_value, bit_length)
            print(f"{display_name} ({bit_length}-bit):")
            print(f"  {hash_value}")
            print()
    
    # Save results to file
    if results:
        output_file = f"{os.path.basename(file_path)}_hashes.txt"
        try:
            with open(output_file, 'w') as f:
                f.write(f"SHA Hashes for: {file_path}\n")
                f.write(f"File size: {os.path.getsize(file_path):,} bytes\n")
                f.write(f"Last modified: {os.path.getmtime(file_path)}\n")
                f.write(f"{'='*80}\n\n")
                
                for display_name, (hash_value, bit_length) in results.items():
                    f.write(f"{display_name} ({bit_length}-bit):\n")
                    f.write(f"{hash_value}\n\n")
            
            print(f"{'='*80}")
            print(f"✓ All hashes saved to: {output_file}")
            
        except Exception as e:
            print(f"Warning: Could not save results to file: {e}")
    
    return results

def main():
    parser = argparse.ArgumentParser(
        description='Calculate and verify SHA hashes of files',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  %(prog)s document.pdf                   # Show all hashes
  %(prog)s document.pdf --sha sha256      # Show only SHA-256
  %(prog)s document.pdf --verify "abc123" --sha sha256
  %(prog)s document.pdf --verify "abc123" --sha sha256 --quiet
        '''
    )
    
    parser.add_argument('file', help='Path to the file to hash')
    
    # Mode selection
    mode_group = parser.add_mutually_exclusive_group()
    mode_group.add_argument('--all', action='store_true', 
                          help='Calculate all SHA variants (default)')
    mode_group.add_argument('--verify', metavar='SIGNATURE', 
                          help='Verify file against given signature')
    
    # SHA algorithm selection
    parser.add_argument('--sha', choices=[
        'sha1', 'sha224', 'sha256', 'sha384', 'sha512',
        'sha3_224', 'sha3_256', 'sha3_384', 'sha3_512',
        'blake2b', 'blake2s'
    ], default='sha256', help='SHA algorithm to use (default: sha256)')
    
    # Output options
    parser.add_argument('--quiet', action='store_true',
                       help='Suppress detailed output (only result)')
    parser.add_argument('--output', metavar='FILE',
                       help='Save hash to specified file')
    
    args = parser.parse_args()
    
    # Check if file exists
    if not os.path.exists(args.file):
        print(f"Error: File '{args.file}' does not exist.")
        sys.exit(1)
    
    # Process based on arguments
    if args.verify:
        # Verification mode
        if not args.quiet:
            print(f"\nVerifying {args.sha.upper()} signature for: {args.file}")
            print(f"Expected signature: {args.verify}")
            print(f"{'='*60}")
        
        verified, calculated_hash, message = verify_signature(
            args.file, args.verify, args.sha
        )
        
        if args.quiet:
            # Quiet mode - only output result
            if verified:
                print("VERIFIED")
            else:
                print("FAILED")
                sys.exit(1)  # Exit with error code for mismatch
        else:
            # Verbose mode
            print(f"\nCalculated hash: {calculated_hash}")
            print(f"\nResult: {message}")
            
            if verified:
                print(f"✓ File integrity confirmed!")
            else:
                print(f"✗ WARNING: File may have been modified or corrupted!")
                print(f"  Expected: {args.verify}")
                print(f"  Got:      {calculated_hash}")
                sys.exit(1)  # Exit with error code
        
    elif args.all or not args.verify:
        # Calculate all hashes or specific hash
        if args.all:
            display_all_hashes(args.file)
        else:
            # Calculate single hash
            result = calculate_sha(args.file, args.sha)
            if result:
                hash_value, bit_length = result
                
                if not args.quiet:
                    print(f"\n{args.sha.upper()} ({bit_length}-bit) hash for: {args.file}")
                    print(f"{'='*60}")
                    print(f"{hash_value}")
                else:
                    print(hash_value)
                
                # Save to output file if specified
                if args.output:
                    try:
                        with open(args.output, 'w') as f:
                            f.write(f"{args.sha.upper()} hash for: {args.file}\n")
                            f.write(f"{hash_value}\n")
                        if not args.quiet:
                            print(f"\n✓ Hash saved to: {args.output}")
                    except Exception as e:
                        print(f"Error saving to file: {e}")

if __name__ == "__main__":
    main()