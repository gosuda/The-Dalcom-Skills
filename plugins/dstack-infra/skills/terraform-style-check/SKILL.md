---
name: terraform-style-check
description: 'Use when writing, reviewing, or generating Terraform HCL that must pass fmt and validate. Not for module authoring, state operations, `terraform apply`, or remote state.'
disable-model-invocation: true
---

# Terraform style check

Bring local Terraform root modules or `.tf` file sets into layout, `snake_case` naming, version-pinning, and security-default compliance, verified via `terraform fmt` and `terraform validate` (local HCL writes only, VCS rollback; never run `terraform apply`/`plan`, mutate state/remotes, install Terraform, or suppress validation diagnostics).

## Nine-step HCL normalization and validation

Require an existing target directory/file list and `terraform` on `PATH` (halt if missing).
1. Bound scope to target `.tf` files (reading `.terraform.lock.hcl` read-only and creating/editing only conventional split targets in step 2; revert and halt immediately on any out-of-scope write).
2. Split misplaced blocks into conventional files: `main.tf` (providers + backend/non-version `terraform` settings), `<resource_type>.tf` (resources), `variables.tf`, `outputs.tf`, and `versions.tf` (`required_version` + `required_providers`).
3. Rename resources, variables, outputs, and locals to descriptive `snake_case` nouns (`aws_instance.web_server`, `vpc_cidr_block`; never `.this` or bare `cidr`).
4. Pin `required_providers` (`= X.Y.Z` or minor-pinned `~> X.Y.Z`, sourcing missing pins from `.terraform.lock.hcl`), registry modules (`version`), and Git modules (`?ref=`), flagging local-path or unresolvable pins for `manual-review`.
5. Enforce security defaults unless an explicit per-resource `# tfsec:ignore` / `# checkov:skip` exists: S3 SSE + all 4 `public_access_block` booleans `true` + `versioning`; deny-all ingress security groups; RDS `storage_encrypted = true` + `publicly_accessible = false`; EC2 `metadata_options.http_tokens = "required"`.
6. Run `terraform fmt -recursive -diff` (or per-file `terraform fmt -diff` on file lists) requiring exit `0`.
7. Run `terraform validate` on directory targets (recording an explicit skip on partial file-list inputs).
8. Re-verify modified files stay strictly within the initial set + conventional step-2 files, and return per-category pass/fail, `fmt`/`validate` exit codes, and touched files.
