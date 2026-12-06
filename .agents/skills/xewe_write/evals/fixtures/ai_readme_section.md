# Fetchbox

Fetchbox — a blazing-fast, robust and seamless download manager — leverages a multi-threaded chunk scheduler to deliver best-in-class throughput.

## Why Fetchbox?

Every download tool in the current open source landscape, with its single-threaded design and its fragile resume logic, wastes bandwidth whenever a mirror drops a connection. Fetchbox doesn't just download files — it orchestrates them. The scheduler wants every connection busy, and the resume layer remembers exactly where each chunk stopped.

## Install

Grab the binary for your platform and drop it on your PATH. That's it. Seriously.

## Configuration

The config file location lookup order matters: the CLI flag first, then `$FETCHBOX_CONFIG`, then `~/.fetchbox.toml`. Make sure you know the settings the daemon reads at startup are cached until restart.
