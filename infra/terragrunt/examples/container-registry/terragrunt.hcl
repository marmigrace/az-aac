terraform_version_constraint  = "= 1.10.5"
terragrunt_version_constraint = "= 0.72.9"

terraform {
  # Copy the Terraform tree, not just the root, so its relative module exists.
  source = "../../../terraform//examples/container-registry"
  # The example root owns the lockfile; never copy generated output back here.
  copy_terraform_lock_file = false

  # Older runs may have left a unit lockfile which Terragrunt copies over the
  # source lockfile. Refuse to use it if the two differ.
  before_hook "check_lockfile" {
    commands = ["init", "validate", "test", "plan", "apply", "destroy", "import", "state", "refresh", "force-unlock", "workspace"]
    execute = [
      "sh", "-c",
      "if [ -e \"$1/.terraform.lock.hcl\" ] && ! cmp -s \"$1/.terraform.lock.hcl\" \"$2/.terraform.lock.hcl\"; then echo 'Unit lockfile differs from example root; reconcile before continuing.' >&2; exit 1; fi",
      "sh", get_terragrunt_dir(), "${get_terragrunt_dir()}/../../../terraform/examples/container-registry"
    ]
  }

  # Run before explicit and automatic init, including offline -backend=false.
  before_hook "check_init_auth" {
    commands = ["init"]
    execute  = concat(["python3", "${get_terragrunt_dir()}/check-backend.py", "--pre-init"], get_terraform_cli_args())
  }

  # In particular, do not plan against local state after init -backend=false.
  before_hook "check_remote_backend" {
    commands = ["plan", "apply", "destroy", "import", "state", "refresh", "force-unlock", "workspace", "taint", "untaint", "output", "console"]
    execute  = ["python3", "${get_terragrunt_dir()}/check-backend.py"]
  }
}

remote_state {
  backend = "azurerm"
  # In pinned Terragrunt 0.72.9 only S3/GCS have storage initialisers.
  # disable_init=true would instead pass -backend=false to Terraform.
  disable_init = false
  # Reuse the old generated filename so cached local-backend configuration is
  # replaced rather than leaving two backend blocks in the working directory.
  generate = {
    path      = "evaluation_backend.tf"
    if_exists = "overwrite_terragrunt"
  }
  config = {
    resource_group_name  = regex("^\\S(?:.*\\S)?$", get_env("ACR_BACKEND_RESOURCE_GROUP"))
    storage_account_name = regex("^\\S(?:.*\\S)?$", get_env("ACR_BACKEND_STORAGE_ACCOUNT"))
    container_name       = regex("^\\S(?:.*\\S)?$", get_env("ACR_BACKEND_CONTAINER"))
    key                  = regex("^\\S(?:.*\\S)?$", get_env("ACR_BACKEND_KEY"))
    use_azuread_auth     = true
  }
}
