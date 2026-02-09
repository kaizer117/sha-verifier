# SHA Hash Calculator & Verifier

A comprehensive Python tool for calculating and verifying SHA cryptographic hashes of files with support for multiple algorithms.

## Features

- **Multiple SHA Algorithms**: Supports SHA-1, SHA-2 family, SHA-3 (Keccak) family, and BLAKE2
- **Signature Verification**: Compare calculated hashes against provided signatures
- **Flexible Output**: Both verbose and quiet modes for automation
- **File Output**: Save hash results to files
- **Error Handling**: Comprehensive error reporting and validation
- **Large File Support**: Efficient memory usage with chunked file reading

## Supported Algorithms

| Algorithm | Bit Length | Notes |
|-----------|------------|-------|
| SHA-1 | 160-bit | **Deprecated** for cryptographic security |
| SHA-224 | 224-bit | SHA-2 family |
| SHA-256 | 256-bit | SHA-2 family (most common) |
| SHA-384 | 384-bit | SHA-2 family |
| SHA-512 | 512-bit | SHA-2 family |
| SHA3-224 | 224-bit | SHA-3 (Keccak) family |
| SHA3-256 | 256-bit | SHA-3 (Keccak) family |
| SHA3-384 | 384-bit | SHA-3 (Keccak) family |
| SHA3-512 | 512-bit | SHA-3 (Keccak) family |
| BLAKE2b | 512-bit | Modern cryptographic hash |
| BLAKE2s | 256-bit | Modern cryptographic hash |

## Installation

### Prerequisites
- Python 3.6 or higher
- No external dependencies required (uses built-in `hashlib`)

### Quick Start
1. Save the script as `sha_verify.py`
2. Make it executable (optional):
   ```bash
   chmod +x sha_verify.py
   ```

## Usage

### Basic Syntax
```bash
python sha_verify.py <file> [options]
```

### Common Examples

#### 1. Calculate all SHA hashes for a file
```bash
python sha_verify.py myfile.iso --all
```

#### 2. Calculate only SHA-256 hash
```bash
python sha_verify.py document.pdf --sha sha256
```

#### 3. Verify file against a known signature
```bash
python sha_verify.py download.exe --verify "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855" --sha sha256
```

#### 4. Quiet mode (for scripting)
```bash
python sha_verify.py backup.tar.gz --verify "abc123..." --sha sha512 --quiet
```

#### 5. Save hash to a file
```bash
python sha_verify.py software.zip --sha sha384 --output hash.txt
```

## Command-line Arguments

### Required Argument
- `file` - Path to the file to process

### Mode Selection (Mutually Exclusive)
| Argument | Description | Default |
|----------|-------------|---------|
| `--all` | Calculate all SHA variants | Default mode |
| `--verify SIGNATURE` | Verify file against given signature | N/A |

### Algorithm Selection
| Argument | Choices | Default | Description |
|----------|---------|---------|-------------|
| `--sha` | sha1, sha224, sha256, sha384, sha512, sha3_224, sha3_256, sha3_384, sha3_512, blake2b, blake2s | sha256 | SHA algorithm to use |

### Output Options
| Argument | Description |
|----------|-------------|
| `--quiet` | Suppress detailed output (only show result) |
| `--output FILE` | Save hash to specified file |

## Output Examples

### Successful Verification
```
Verifying SHA256 signature for: important.zip
Expected signature: e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
============================================================

Calculated hash: e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855

Result: ✓ Signature VERIFIED with SHA256 (256-bit)
✓ File integrity confirmed!
```

### Failed Verification
```
Verifying SHA512 signature for: download.exe
Expected signature: abc123def456...
============================================================

Calculated hash: f2ca1bb6c7e907d06dafe4687e579fce76b37e4e93b7605022da52e6ccc26fd2

Result: ✗ Signature MISMATCH with SHA512 (512-bit)
✗ WARNING: File may have been modified or corrupted!
  Expected: abc123def456...
  Got:      f2ca1bb6c7e907d06dafe4687e579fce76b37e4e93b7605022da52e6ccc26fd2
```

### All Hashes Output
```
===============================================================================
Calculating ALL SHA hashes for: myfile.iso
File size: 1,234,567,890 bytes
===============================================================================

SHA-1 (160-bit):
  da39a3ee5e6b4b0d3255bfef95601890afd80709

SHA-224 (224-bit):
  d14a028c2a3a2bc9476102bb288234c415a2b01f828ea62ac5b3e42f
... (more hashes)
```

## Exit Codes

The script uses standard Unix exit codes:

| Code | Meaning | Description |
|------|---------|-------------|
| 0 | Success | Operation completed successfully |
| 1 | Failure | File not found, permission denied, or signature mismatch |
| 2 | Usage Error | Invalid arguments or syntax |

## Use Cases

### 1. File Integrity Verification
```bash
# Download verification
python sha_verify.py downloaded_file.iso --verify "known_sha256_hash" --sha sha256

# Backup verification
python sha_verify.py backup.tar.gz --verify "$(cat backup.sha256)" --sha sha256
```

### 2. Security Auditing
```bash
# Generate hash manifest for directory
for file in *.exe; do
    python sha_verify.py "$file" --sha sha512 --quiet >> manifest.txt
done
```

### 3. Integration in CI/CD Pipelines
```bash
# In a Jenkins/GitHub Actions pipeline
if ! python sha_verify.py artifact.jar --verify "$ARTIFACT_SHA" --sha sha256 --quiet; then
    echo "Artifact verification failed!"
    exit 1
fi
```

### 4. Forensic Analysis
```bash
# Create comprehensive hash database
python sha_verify.py evidence.img --all
```

## Advanced Usage

### Bash Script Integration
```bash
#!/bin/bash
# verify_script.sh

FILE="$1"
EXPECTED_HASH="$2"

if python sha_verify.py "$FILE" --verify "$EXPECTED_HASH" --sha sha256 --quiet; then
    echo "Verification successful"
    # Continue processing
else
    echo "Verification failed"
    exit 1
fi
```

### Batch Processing
```bash
# Process multiple files
for file in /path/to/files/*; do
    echo "Processing $(basename "$file")..."
    python sha_verify.py "$file" --sha sha256 --output "${file}.sha256"
done
```

### Docker Container Usage
```bash
# Build Docker image
docker build -t sha-verifier .

# Run in container
docker run -v $(pwd):/data sha-verifier /data/myfile.tar --sha sha512
```

## Security Notes

1. **SHA-1 Deprecation**: SHA-1 is considered cryptographically broken and should not be used for security purposes
2. **Algorithm Selection**:
   - For general purpose: SHA-256 or SHA-512
   - For maximum security: SHA3-512 or BLAKE2b
   - For speed: BLAKE2b
3. **Signature Handling**: Always verify signatures from trusted sources

## Troubleshooting

### Common Issues

1. **"File not found" error**
   - Check file path and permissions
   - Use absolute paths if needed

2. **Permission denied**
   - Run with appropriate permissions
   - Check file ownership

3. **Invalid signature format**
   - Remove spaces, colons, or other formatting
   - Ensure correct case (script handles case-insensitive comparison)

4. **Algorithm not supported**
   - Check spelling of algorithm name
   - Use `--help` to see supported algorithms

### Debug Mode
For troubleshooting, you can add debug prints or run with:
```bash
python -c "import hashlib; print(hashlib.algorithms_available)"
```

## Performance

- **Memory Efficient**: Uses chunked reading (64KB chunks)
- **Large Files**: Can handle files of any size
- **Speed**: Performance varies by algorithm (SHA-256 is typically fastest)

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This script is provided under the MIT License. See LICENSE file for details.

## Acknowledgments

- Built with Python's standard `hashlib` library
- Inspired by common checksum verification needs
- Thanks to the cryptographic community for algorithm development

---

**Note**: This tool is for file integrity verification. For cryptographic security applications, always use up-to-date, audited cryptographic libraries and follow security best practices.