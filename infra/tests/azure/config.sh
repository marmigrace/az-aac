# shellcheck shell=bash
# The settings for the Azure test kits. This is the one place that names a region.
# lib.sh sources it, so run.sh, prerequisites.sh, teardown.sh and setup-groups.sh
# all read it. The workflows read it too. To move the tests to another region,
# change TEST_LOCATION here, or set the same variable in the environment for one
# run. Nothing else needs editing.
#
# Plain shell variables only. No secrets, and no subscription or tenant IDs.
# Every variable below can be set in the environment before the script runs; the
# value in the environment wins.

# Source this file once per shell. A second source would read TEST_TAGS back as
# an array and lose all but its first tag.
[[ -n ${AAC_TEST_CONFIG_LOADED:-} ]] && return 0
AAC_TEST_CONFIG_LOADED=1

# The Azure region the tests run in, and the three-digit instance in every name.
# shellcheck disable=SC2034
TEST_LOCATION=${TEST_LOCATION:-eastus}
# shellcheck disable=SC2034
TEST_SUFFIX=${TEST_SUFFIX:-001}
# The organisation part of every test name.
# shellcheck disable=SC2034
TEST_ORG=${TEST_ORG:-aactest}

# Region codes. The short forms are the abbreviations in the Microsoft Cloud
# Adoption Framework (Azure naming and tagging guidance, "Abbreviations for
# Azure regions"). Add a region by adding a line. A location that is not listed
# is refused, because a guessed code would give a wrong name.
region_code() {
  case $1 in
    eastus) echo eus ;;
    eastus2) echo eus2 ;;
    westus2) echo wus2 ;;
    centralus) echo cus ;;
    westeurope) echo weu ;;
    northeurope) echo neu ;;
    uksouth) echo uks ;;
    australiaeast) echo aue ;;
    southeastasia) echo sea ;;
    *) return 1 ;;
  esac
}
# Empty when TEST_LOCATION is not listed. lib.sh's require_region stops on that.
TEST_REGION_CODE=$(region_code "$TEST_LOCATION" 2>/dev/null) || TEST_REGION_CODE=""

# Names that already exist in Azure and cannot change without rebuilding what is
# in them. They are exceptions to the naming convention, so they are set here
# by hand and do not follow the region code. Delete these four lines, and the
# defaults below build the names from the region code, once the old ones are gone.
# shellcheck disable=SC2034
IDENTITY_GROUP=${IDENTITY_GROUP:-rg-aactest-platform-test-001}
# shellcheck disable=SC2034
IDENTITY=${IDENTITY:-id-aactest-github-test-australiaeast-001}
# shellcheck disable=SC2034
OWNER_IDENTITY=${OWNER_IDENTITY:-id-aactest-owner-test-australiaeast-001}
# shellcheck disable=SC2034
CLUSTER_IDENTITY=${CLUSTER_IDENTITY:-id-aactest-aks-test-australiaeast-001}

# Defaults for the names above, built from the region code of TEST_LOCATION.
# shellcheck disable=SC2034
IDENTITY_GROUP=${IDENTITY_GROUP:-rg-${TEST_ORG}-platform-test-${TEST_REGION_CODE}-${TEST_SUFFIX}}
# shellcheck disable=SC2034
IDENTITY=${IDENTITY:-id-${TEST_ORG}-github-test-${TEST_REGION_CODE}-${TEST_SUFFIX}}
# shellcheck disable=SC2034
OWNER_IDENTITY=${OWNER_IDENTITY:-id-${TEST_ORG}-owner-test-${TEST_REGION_CODE}-${TEST_SUFFIX}}
# shellcheck disable=SC2034
CLUSTER_IDENTITY=${CLUSTER_IDENTITY:-id-${TEST_ORG}-aks-test-${TEST_REGION_CODE}-${TEST_SUFFIX}}

# The shared observability sink: one Log Analytics workspace and one
# workspace-based Application Insights component that every test can send to.
# setup-groups.sh makes them, in the group it already makes for log-analytics.
# run.sh, prerequisites.sh and teardown.sh never touch them, so they outlive every
# test run. LAW_GROUP must be that group, so it follows the region code.
# LAW_RETENTION_DAYS is 30. Azure refused 4 days on a workspace on 2026-12-09
# ("'RetentionInDays' property doesn't match the SKU limits"), so 30 is the
# shortest this workspace takes. A single table can keep data for less (4 days is
# the shortest Microsoft Learn gives for a table). Setup reads back the value
# Azure stored and stops if it differs.
# shellcheck disable=SC2034
LAW_NAME=${LAW_NAME:-law-${TEST_ORG}-test-${TEST_REGION_CODE}-${TEST_SUFFIX}}
# shellcheck disable=SC2034
LAW_APPINSIGHTS_NAME=${LAW_APPINSIGHTS_NAME:-appi-${TEST_ORG}-test-${TEST_REGION_CODE}-${TEST_SUFFIX}}
# shellcheck disable=SC2034
LAW_GROUP=${LAW_GROUP:-rg-${TEST_ORG}-law-test-${TEST_REGION_CODE}-${TEST_SUFFIX}}
# shellcheck disable=SC2034
LAW_RETENTION_DAYS=${LAW_RETENTION_DAYS:-30}
# shellcheck disable=SC2034
LAW_DAILY_CAP_GB=${LAW_DAILY_CAP_GB:-1}

# Tags for the test resource groups and for what the kits create. In the
# environment, give them as one string separated by spaces.
# shellcheck disable=SC2034
read -r -a TEST_TAGS <<<"${TEST_TAGS:-cost_centre=test owner=test environment=test data_classification=public}"
