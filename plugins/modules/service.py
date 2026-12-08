# (c) 2026 Vladimir Botka <vbotka@gmail.com>
# SPDX-License-Identifier: BSD-2-Clause

from __future__ import annotations

DOCUMENTATION = r"""
module: service
short_description: FreeBSD control (start/stop/etc.) or list system services
version_added: '1.0.0'
author:
  - Vladimir Botka (@vbotka)
description:
  - A wrapper to the FreeBSD C(service) command.
options:
  script:
    description:
      - rc.d script name.
      - Required unless O(list_enabled) is V(true).
    type: str
  command:
    description:
      - rc.d script command.
      - Required when O(script) is specified unless O(synopsis) is V(true).
    type: str
  env:
    description:
      - Set environment variables before starting the script.
      - Available in FreeBSD 14.0 and later.
    type: dict
  jail:
    description:
      - Perform the given actions under the named jail.
      - The O(jail) value can be either a jail ID or a jail name.
      - Jail name doesn't work in C(iocage) jails. Use JID.
    type: str
  list_enabled:
    description:
      - List enabled services and exit.
      - This option ignores C(check_mode).
    type: bool
    default: false
  synopsis:
    description:
      - Get script commands synopsis. Return attribute C(synopsis) and exit.
      - O(script) is required. Other options are ignored.
      - This option ignores C(check_mode).
    type: bool
    default: false
    version_added: '0.6.6'
  wait:
    description:
      - Wait (in seconds) for a command C(service <script> <command>) to complete before capturing status.
      - The status before and after the command is compared and if they are
        different the module returns C(changed=true).
      - Must be greater than or equal to V(0). The default is V(0.5) (500ms).
    type: float
    default: 0.5
    version_added: '0.6.6'
notes:
  - Supports C(check_mode) except O(synopsis) and O(list_enabled). These two
    options return data also in C(check_mode). All commands return
    C(changed=false) in C(check_mode).
  - Commands C(rcvar), C(status), C(start), C(stop), and C(restart) return parsed output.
  - The module ignores C(rc=1). For example, the binary C(service) returns
    C(rc=1) for status C(not running) or C(already running). These are not
    treated as errors in this module. In this case, the module returns C(rc=0)
    to avoid failure.
  - For commands that change the result of C(status) or C(enabled) the module
    reports C(changed=true) when C(status) or C(enabled) before and after the
    command C(service <script> <command>) are different. In this case, the
    module also returns the dictionary C(state).
  - Set environment C(ANSIBLE_DEBUG=true) to enable the debug output. See RETURN
    VALUES C(module_args) in the registered output of the module.
  - The functionality of the binary C(service) options C(-l), C(-R), C(-r), and
    C(-v) are not implemented.
seealso:
  - name: man service
    description: service -- control (start/stop/etc.) or list system services
    link: https://man.freebsd.org/cgi/man.cgi?service(8)
  - name: Practical rc.d scripting in BSD
    description: Reference points for further study of the design and efficient application of rc.d.
    link: https://docs.freebsd.org/en/articles/rc-scripting/
"""

EXAMPLES = r"""
---
- name: Get sshd ON/OFF knob value.
  register: out
  vbotka.freebsd.service:
    script: sshd
    command: rcvar

# out:
#   changed: false
#   failed: false
#   rc: 0
#   rcvar:
#     sshd_enable: 'YES'
#   stderr: ''
#   stderr_lines: []
#   stdout: |-
#     # sshd : Secure Shell Daemon
#     #
#     sshd_enable="YES"
#     #   (default: "")

---
- name: Get /usr/local/etc/rc.d/apcupsd status.
  register: out
  vbotka.freebsd.service:
    script: apcupsd
    command: status

# out:
#   changed: false
#   failed: false
#   rc: 0
#   status: stopped
#   stderr: ''
#   stderr_lines: []
#   stdout: apcupsd is not running.

---
- name: Get /usr/local/etc/rc.d/apcupsd rcvar.
  register: out
  vbotka.freebsd.service:
    script: apcupsd
    command: rcvar

# out:
#   changed: false
#   failed: false
#   rc: 0
#   rcvar:
#     apcupsd_enable: 'NO'
#   stderr: ''
#   stderr_lines: []
#   stdout: |-
#     # apcupsd
#     #
#     apcupsd_enable="NO"
#     #   (default: "")

---
- name: Start apcupsd.
  register: out
  vbotka.freebsd.service:
    script: apcupsd
    command: onestart

# out:
#   changed: true
#   failed: false
#   onestart: Starting apcupsd.
#   rc: 0
#   state:
#     post: apcupsd is running as pid 88647.
#     pre: apcupsd is not running.
#   stderr: ''
#   stderr_lines: []
#   stdout: Starting apcupsd.

---
- name: List enabled services.
  register: out
  vbotka.freebsd.service:
    list_enabled: true

# out:
#   changed: false
#   failed: false
#   rc: 0
#   stderr: ''
#   stderr_lines: []
#   stdout: |-
#     /etc/rc.d/auditd
#     /etc/rc.d/bgfsck
#     /etc/rc.d/blacklistd
#     /etc/rc.d/cleanvar

---
- name: Get script sshd commands synopsis.
  register: out
  vbotka.freebsd.service:
    script: sshd
    synopsis: true

# out:
#   changed: false
#   failed: false
#   rc: 0
#   stderr: >-
#     Usage: /etc/rc.d/sshd [fast|force|one|quiet]
#     (start|stop|restart|rcvar|enable|disable|delete|enabled|describe|extracommands|configtest|keygen|reload|status|poll)
#   stdout: ''
#   stdout_lines: []
#   synopsis:
#     cmds:
#       - start
#       - stop
#       - restart
#       - rcvar
#       - enable
#       - disable
#       - delete
#       - enabled
#       - describe
#       - extracommands
#       - configtest
#       - keygen
#       - reload
#       - status
#       - poll
#     prefix:
#       - fast
#       - force
#       - one
#       - quiet

---
- name: Get sshd_enable values from the jails.
  register: out
  vbotka.freebsd.service:
    jail: "{{ item }}"
    script: sshd
    command: rcvar
    env:
      HOME: /
      PATH: /sbin:/bin:/usr/sbin:/usr/bin
  loop: [147, 148, 149]

- name: Display the dictionary using rcvar.
  vars:
    keys: "{{ out.results | map(attribute='item') }}"
    vals: "{{ out.results | map(attribute='rcvar') }}"
    jail_rcvar: "{{ dict(keys | zip(vals)) }}"
  ansible.builtin.debug:
    var: jail_rcvar

# jail_rcvar:
#   147:
#     sshd_enable: 'YES'
#   148:
#     sshd_enable: 'YES'
#   149:
#     sshd_enable: 'YES'
"""

RETURN = r"""
module_args:
  description: Information on how the module was invoked.
  returned: debug
  type: dict
rc:
  description: Normalized return code of the command (C(rc=1) is normalized to C(0)).
  returned: always
  type: int
stdout:
  description: Standard output of the command.
  returned: always
  type: str
stderr:
  description: Standard error of the command.
  returned: always
  type: str
synopsis:
  description: Script commands synopsis.
  returned: When O(synopsis) is V(true)
  type: dict
  contains:
    prefix:
      description: Supported command prefixes (e.g., C(fast), C(force), C(one), C(quiet)).
      type: list
      elements: str
    cmds:
      description: Supported base commands.
      type: list
      elements: str
state:
  description: Pre- and post-execution service state when a change occurred.
  returned: When O(command) changes the service status or enabled state
  type: dict
  contains:
    pre:
      description: Service status output or enabled boolean before command execution.
      type: raw
    post:
      description: Service status output or enabled boolean after command execution.
      type: raw
rcvar:
  description: Parsed rcvar key/value pairs (or error output if C(rc=1)).
  returned: When O(command) is C(rcvar) (with optional prefix)
  type: raw
status:
  description: Parsed service status (C(running), C(stopped), or C(unknown)).
  returned: When O(command) is C(status) (with optional prefix)
  type: str
"""

import itertools
import os
import re
import shlex
from time import sleep

from ansible.module_utils.basic import AnsibleModule

DEFAULT_RC_DIRS = ('/etc/rc.d', '/usr/local/etc/rc.d')
COMMANDS_STATUS = ('start', 'stop', 'restart', 'reload', 'keygen')
COMMANDS_ENABLED = ('enable', 'disable', 'delete')
FALLBACK_CMDS = ['start', 'stop', 'restart', 'status', 'rcvar', 'reload', 'enable', 'disable', 'enabled']


def _command_fail(module, label, cmd, rc, stdout, stderr):
    """Fail the module with command execution details."""
    cmd_str = ' '.join(shlex.quote(c) for c in cmd) if isinstance(cmd, list) else str(cmd)
    module.fail_json(msg=label, cmd=cmd_str, rc=rc, stdout=stdout, stderr=stderr)


def _strip_prefix(command, cmds, prefix):
    """Return the base rc.d command after stripping a recognized prefix."""
    if command in cmds:
        return command
    for p in prefix:
        if command.startswith(p) and command[len(p):] in cmds:
            return command[len(p):]
    return command


def _parse_command_output(base_command, rc, out, err):
    """Parse rc.d command output based on the base command."""
    data = out if rc == 0 else (err or out)

    if base_command == 'enabled':
        return rc == 0

    if base_command == 'rcvar':
        if rc == 1:
            return data
        parsed = {}
        pattern = re.compile(r'^([A-Za-z_][A-Za-z0-9_]*)=(?:"([^"]*)"|\'([^\']*)\'|(.*))$')
        for line in data.splitlines():
            line = line.strip()
            if not line or line.startswith('#'):
                continue
            match = pattern.match(line)
            if match:
                key = match.group(1)
                val = next((g for g in match.groups()[1:] if g is not None), '')
                parsed[key] = val
        return parsed

    if base_command == 'status':
        combined = f'{out}\n{err}'
        if re.search(r'\bis\s+not\s+running\b', combined, re.IGNORECASE):
            return 'stopped'
        if re.search(r'\bis\s+running\b', combined, re.IGNORECASE):
            return 'running'
        return 'unknown'

    if base_command in ('start', 'stop', 'restart'):
        lines = [line.strip() for line in (out.strip() or err.strip()).splitlines() if line.strip()]
        if not lines:
            return 'void'
        return lines[-1]

    return 'Not parsed.'


def _parse_script_synopsis(output):
    """
    Parse script commands synopsis from rc.d usage output.
    Handles standard rc.d usage lines such as:
    'Usage: /etc/rc.d/sshd [fast|force|one|quiet] (start|stop|restart)'
    'Usage: /usr/local/etc/rc.d/custom {start|stop|restart}'
    """
    normalized = re.sub(r'\\\s*\n\s*', ' ', output or '')
    usage_line = ''
    for line in normalized.splitlines():
        if re.search(r'[\(\{].*[\)\}]', line) or line.lstrip().lower().startswith('usage:'):
            usage_line = line
            if re.search(r'[\(\{].*[\)\}]', line):
                break

    prefix_match = re.search(r'\[(.*?)\]\s*[\(\{](.*?)[\)\}]', usage_line)
    simple_match = re.search(r'[\(\{](.*?)[\)\}]', usage_line)

    prefix = []
    cmds = []

    if prefix_match:
        prefix = [p.strip() for p in prefix_match.group(1).split('|') if p.strip()]
        cmds = [c.strip() for c in prefix_match.group(2).split('|') if c.strip()]
    elif simple_match:
        cmds = [c.strip() for c in simple_match.group(1).split('|') if c.strip()]
    else:
        cmds = list(FALLBACK_CMDS)

    commands = list(cmds)
    if prefix:
        commands.extend(''.join(c) for c in itertools.product(prefix, cmds))

    return commands, cmds, prefix


def _find_host_script(module, service_cmd, script):
    """Locate an executable rc.d script on the host without searching $PATH."""
    for directory in DEFAULT_RC_DIRS:
        candidate = os.path.join(directory, script)
        if os.path.isfile(candidate) and os.access(candidate, os.X_OK):
            return candidate

    rc, out, err = module.run_command(service_cmd + ['-l'])
    if rc != 0:
        _command_fail(module, 'Failed to list rc.d scripts.', service_cmd + ['-l'], rc, out, err)

    for path in out.splitlines():
        path = path.strip()
        if path and os.path.basename(path) == script and os.path.isfile(path) and os.access(path, os.X_OK):
            return path

    return None


def _get_script_usage(module, service_cmd, script, jail):
    """Execute the script without a valid command to retrieve its usage synopsis."""
    if jail:
        cmd = service_cmd + [script, '']
        rc, out, err = module.run_command(cmd)
        if rc > 1:
            _command_fail(module, 'Failed to execute rc.d script for usage synopsis.', cmd, rc, out, err)
        if 'does not exist in' in err or ('jail "' in err and 'not found' in err):
            _command_fail(module, f"Could not find rc.d script '{script}' in jail '{jail}'.", cmd, rc, out, err)
        if re.search(r'^\s*usage:\s+service\b', err, re.IGNORECASE | re.MULTILINE):
            cmd = service_cmd + [script, '__synopsis__']
            rc, out, err = module.run_command(cmd)
            if rc > 1:
                _command_fail(module, 'Failed to execute rc.d script for usage synopsis.', cmd, rc, out, err)
            if 'does not exist in' in err or ('jail "' in err and 'not found' in err):
                _command_fail(module, f"Could not find rc.d script '{script}' in jail '{jail}'.", cmd, rc, out, err)
        return out, err

    script_path = _find_host_script(module, service_cmd, script)
    if not script_path:
        module.fail_json(msg=f"Could not find executable rc.d script '{script}' in rc.d directories.")

    rc, out, err = module.run_command([script_path])
    if rc > 1:
        _command_fail(module, 'Failed to execute rc.d script for usage synopsis.', [script_path], rc, out, err)
    return out, err


def _get_state(module, base_cmd, script, base_command, cmds, wait):
    """Capture the current status or enabled state of the service."""
    if base_command in COMMANDS_STATUS and 'status' in cmds:
        if wait > 0:
            sleep(wait)
        cmd = base_cmd + [script, 'status']
        rc, out, err = module.run_command(cmd)
        if rc > 1:
            _command_fail(module, 'Status check failed.', cmd, rc, out, err)
        return out.strip()

    if base_command in COMMANDS_ENABLED and 'enabled' in cmds:
        cmd = base_cmd + [script, 'enabled']
        rc, out, err = module.run_command(cmd)
        if rc > 1:
            _command_fail(module, 'Enabled check failed.', cmd, rc, out, err)
        return rc == 0

    return None


def _finalize_result(module, result):
    """Attach optional debug information and exit."""
    if module._debug:
        result['module_args'] = dict(module.params)
    module.exit_json(**result)


def run_module():
    module_args = dict(
        script=dict(type='str'),
        command=dict(type='str'),
        env=dict(type='dict'),
        jail=dict(type='str'),
        list_enabled=dict(type='bool', default=False),
        synopsis=dict(type='bool', default=False),
        wait=dict(type='float', default=0.5),
    )

    module = AnsibleModule(
        argument_spec=module_args,
        required_if=[
            ['list_enabled', False, ['script']],
        ],
        mutually_exclusive=[
            ['list_enabled', 'synopsis'],
            ['list_enabled', 'command'],
        ],
        supports_check_mode=True,
    )

    p = module.params
    script = p['script']
    command = p['command']
    env = p['env']
    jail = p['jail']
    list_enabled = p['list_enabled']
    synopsis = p['synopsis']
    wait = p['wait']

    if wait < 0:
        module.fail_json(msg="Parameter 'wait' must be greater than or equal to 0.")

    if not list_enabled and not script:
        module.fail_json(msg="Parameter 'script' is required unless 'list_enabled' is true.")

    if not list_enabled and not synopsis and not command:
        module.fail_json(msg=f"Parameter 'command' is required for script '{script}'.")

    if env:
        for k, v in env.items():
            if not k or '=' in str(k):
                module.fail_json(msg=f"Invalid environment variable name '{k}'.")
            if v is None:
                module.fail_json(msg=f"Environment variable '{k}' cannot be null.")

    service_path = module.get_bin_path('service', required=True)
    service_cmd = [service_path]
    if jail:
        service_cmd.extend(['-j', jail])

    # Option 1: List enabled services
    if list_enabled:
        cmd = service_cmd + ['-e']
        rc, out, err = module.run_command(cmd)
        if rc != 0:
            _command_fail(module, 'Command failed.', cmd, rc, out, err)

        lines = sorted(line for line in out.splitlines() if line.strip())
        _finalize_result(
            module,
            dict(
                changed=False,
                rc=rc,
                stdout='\n'.join(lines),
                stderr=err,
            ),
        )

    base_cmd = list(service_cmd)
    if env:
        for k, v in env.items():
            base_cmd.extend(['-E', f'{k}={v}'])

    # Option 2: Get script usage / synopsis
    out, err = _get_script_usage(module, service_cmd, script, jail)
    commands, cmds, prefix = _parse_script_synopsis(f'{err}\n{out}')

    if synopsis:
        _finalize_result(
            module,
            dict(
                changed=False,
                rc=0,
                stdout=out,
                stderr=err,
                synopsis=dict(prefix=prefix, cmds=cmds),
            ),
        )

    if command not in commands:
        module.fail_json(msg=f"Command '{command}' is invalid for script '{script}'. Valid options: {commands}")

    full_cmd = base_cmd + [script, command]

    if module.check_mode:
        cmd_str = ' '.join(shlex.quote(c) for c in full_cmd)
        _finalize_result(
            module,
            dict(
                changed=False,
                rc=0,
                msg=f"In check mode, command '{cmd_str}' would have run.",
            ),
        )

    base_command = _strip_prefix(command, cmds, prefix)
    track_state = (
        (base_command in COMMANDS_STATUS and 'status' in cmds)
        or (base_command in COMMANDS_ENABLED and 'enabled' in cmds)
    )

    state_pre = _get_state(module, base_cmd, script, base_command, cmds, 0) if track_state else None

    rc, out, err = module.run_command(full_cmd)
    if rc > 1:
        _command_fail(module, 'Service command failed.', full_cmd, rc, out, err)

    result = dict(
        stdout=out,
        stderr=err,
        rc=0,
    )
    result[command] = _parse_command_output(base_command, rc, out, err)

    if track_state:
        state_post = _get_state(module, base_cmd, script, base_command, cmds, wait)
        if state_pre != state_post:
            result['changed'] = True
            result['state'] = dict(pre=state_pre, post=state_post)
        else:
            result['changed'] = False
    else:
        result['changed'] = False

    _finalize_result(module, result)


def main():
    run_module()


if __name__ == '__main__':
    main()
