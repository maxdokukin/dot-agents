# Fetchbox

Fetchbox is a download manager that splits each file into chunks and fetches them over several connections at once, so that large downloads finish sooner.

## Why Fetchbox?

Most download tools use one connection per file. Their resume logic also breaks when a mirror drops a connection, so they waste bandwidth. Fetchbox schedules the chunks itself. It keeps every connection busy, and it records where each chunk stopped so that it can resume from there.

## Install

Download the binary for your platform and put it in a folder on your `PATH`.

## Configuration

Fetchbox looks for its config file in this order: the path given with the CLI flag, then `$FETCHBOX_CONFIG`, then `~/.fetchbox.toml`. The daemon reads its settings once at startup and keeps them until you restart it.
