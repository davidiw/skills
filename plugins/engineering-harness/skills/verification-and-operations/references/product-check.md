# Repeatable product check

For an ongoing project driver or a maintenance handoff, use [driver authoring and maintenance](reusable-product-verification.md).

Start from a known state with the existing driver. Take the action through the
normal entry point and assert the result using the surface that exposes the
promise. For example, query an accessible control by its rendered role and
name. An element ID can survive the loss of its accessible name.

On a disposable copy, remove just the promised behavior or use the original
broken revision. Run the same check, confirm it fails at the intended assertion,
and rerun on the restored candidate. If another engineer needs to repeat the
journey, leave the setup, action, assertion and cleanup with its existing test
or runbook. Keep evidence the cleanup would otherwise erase.
