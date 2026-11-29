"""Analyze ISO-style server logs without overwriting the source file."""
import argparse
from datetime import datetime
import os
import sys

LEVELS = {'DEBUG', 'INFO', 'WARNING', 'ERROR', 'CRITICAL'}


def parse_log_line(line):
    """Parse YYYY-MM-DD HH:MM:SS LEVEL message; reject malformed entries."""
    parts = line.strip().split(maxsplit=3)
    if len(parts) != 4:
        raise ValueError('expected date, time, status, and message')
    date, time, status, message = parts
    timestamp = datetime.strptime(f'{date} {time}', '%Y-%m-%d %H:%M:%S')
    status = status.upper()
    if status not in LEVELS:
        raise ValueError(f'unknown status: {status}')
    return {'timestamp': timestamp, 'status': status, 'message': message}


def generate_report(data, skipped=0):
    """Format counts, chronological error range, and actionable error messages."""
    errors = list(filter(lambda entry: entry['status'] in ('ERROR', 'CRITICAL'), data))
    lines = ['SERVER ERROR REPORT', '===================',
             f'Valid log entries: {len(data)}', f'Malformed lines skipped: {skipped}',
             f'Total errors (ERROR + CRITICAL): {len(errors)}',
             f"ERROR: {sum(entry['status'] == 'ERROR' for entry in errors)}",
             f"CRITICAL: {sum(entry['status'] == 'CRITICAL' for entry in errors)}"]
    if errors:
        timestamps = [entry['timestamp'] for entry in errors]
        lines += [f'Earliest error: {min(timestamps):%Y-%m-%d %H:%M:%S}',
                  f'Latest error: {max(timestamps):%Y-%m-%d %H:%M:%S}', '', 'Error details:']
        for entry in sorted(errors, key=lambda item: item['timestamp']):
            lines.append(f"{entry['timestamp']:%Y-%m-%d %H:%M:%S} {entry['status']}: {entry['message']}")
    else:
        lines.append('No ERROR or CRITICAL entries found.')
    return '\n'.join(lines) + '\n'


def analyze_file(input_path, output_path):
    """Read first, then report. Exceptions are translated into messages by main()."""
    # realpath catches symlinks; samefile additionally catches hard-linked paths.
    if os.path.realpath(input_path) == os.path.realpath(output_path):
        raise ValueError('input and output paths must be different')
    if os.path.exists(input_path) and os.path.exists(output_path):
        if os.path.samefile(input_path, output_path):
            raise ValueError('input and output refer to the same file')
    if not os.path.exists(input_path):
        raise FileNotFoundError(f'log file not found: {input_path}')
    records, skipped = [], 0
    with open(input_path, 'r', encoding='utf-8') as source:
        for line in source:
            if not line.strip():
                continue
            try:
                records.append(parse_log_line(line))
            except ValueError:
                skipped += 1
    report = generate_report(records, skipped)
    with open(output_path, 'w', encoding='utf-8') as destination:
        destination.write(report)
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', default='server_logs.txt', help='UTF-8 source log (default: server_logs.txt)')
    parser.add_argument('--output', default='error_report.txt', help='report to create or replace (default: error_report.txt)')
    args = parser.parse_args(argv)
    try:
        report = analyze_file(args.input, args.output)
    except FileNotFoundError as error:
        print(f'File not found: {error}. Check --input and the output directory.', file=sys.stderr)
    except PermissionError:
        print('Permission denied. Check read/write access to the selected files.', file=sys.stderr)
    except UnicodeError:
        print('Cannot decode the log. Please provide a UTF-8 text file.', file=sys.stderr)
    except ValueError as error:
        print(f'Invalid request: {error}', file=sys.stderr)
    except OSError as error:
        print(f'File operation failed: {error}', file=sys.stderr)
    else:
        print(report, end='')
        print(f'Report saved to {os.path.abspath(args.output)}')
        return 0
    return 1


if __name__ == '__main__':
    raise SystemExit(main())
