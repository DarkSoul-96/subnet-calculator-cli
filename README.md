# subnet-calculator-cli

[![CI](https://github.com/DarkSoul-96/subnet-calculator-cli/actions/workflows/ci.yml/badge.svg)](https://github.com/DarkSoul-96/subnet-calculator-cli/actions/workflows/ci.yml)

**Network, broadcast & usable hosts from any IP/CIDR — offline, in one command.**
For networking and cybersecurity learners who want the answer *and* the binary behind it. No dependencies, nothing leaves your machine.

**الشبكة والبرودكاست والهوستات القابلة للاستخدام من أي IP/CIDR — أوفلاين، بأمر واحد.**
لدارسي الشبكات والأمن السيبراني اللي عايزين النتيجة *والثنائي اللي وراها*. من غير أي مكتبات، ومفيش حاجة بتطلع من جهازك.

> **Transparency | الشفافية:** Built with AI assistance under Mohamed's supervision and review — not hand-written by him, and never claimed to be.
> اتعمل بمساعدة الذكاء الاصطناعي وتحت إشراف محمد ومراجعته — مش مكتوب بإيده، ومش بندّعي غير كده.

## Try it | جرّب

```bash
git clone https://github.com/DarkSoul-96/subnet-calculator-cli.git
cd subnet-calculator-cli
python3 subnet_calculator.py 192.168.1.10/24
```

```text
Network (CIDR)                     192.168.1.0/24
Netmask                            255.255.255.0
Wildcard mask                      0.0.0.255
Network address                    192.168.1.0
Broadcast address                  192.168.1.255
First usable host                  192.168.1.1
Last usable host                   192.168.1.254
Total addresses                    256
Usable hosts                       254
Private range                      yes
Network (binary)                   11000000.10101000.00000001.00000000
Netmask (binary)                   11111111.11111111.11111111.00000000
```

## Details | التفاصيل

```bash
# Netmask form instead of CIDR
python3 subnet_calculator.py "10.0.5.9 255.255.255.192"

# Arabic labels | عناوين بالعربية
python3 subnet_calculator.py --lang ar 10.0.5.9/26

# "I need 500 hosts — how big a subnet?"
python3 subnet_calculator.py --hosts 500
# 500 usable hosts need at least a /23 subnet

# Is this address inside that network? (exit code 0 = yes, 1 = no)
python3 subnet_calculator.py 192.168.1.0/24 --contains 192.168.1.9

# Machine-readable output, IPv6 works too
python3 subnet_calculator.py --json 2001:db8::1/64
```

- IPv4 and IPv6, including `/31` point-to-point links (RFC 3021) and bare IPs as host routes.
- Shows private / loopback / link-local / multicast flags and the binary view for studying.
- Python 3.9+, standard library only. No network calls — it never pings or resolves anything.

### Tests | الاختبارات

```bash
python3 -m unittest discover -s tests -v
```

15 tests covering CIDR and netmask forms, `/31`, IPv6, host-count sizing, containment checks, and CLI exit codes.

## License

MIT — see [LICENSE](LICENSE).
