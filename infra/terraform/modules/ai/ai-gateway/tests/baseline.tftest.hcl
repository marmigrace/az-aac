# Only a mocked plan. All identifiers and hostnames are synthetic.
mock_provider "azurerm" {
  mock_data "azurerm_client_config" {
    defaults = { subscription_id = "00000000-0000-0000-0000-000000000000" }
  }
}

variables {
  api_management_id = "/subscriptions/00000000-0000-0000-0000-000000000000/resourceGroups/rg-lab/providers/Microsoft.ApiManagement/service/apim-lab"
  api_name          = "lab-chat"
  tenant_id         = "00000000-0000-0000-0000-000000000001"
  client_id         = "00000000-0000-0000-0000-000000000002"
  audience          = "00000000-0000-0000-0000-000000000003"
  deployment_name   = "lab-model"
  api_version       = "2024-10-21"
  calls_per_minute  = 1
  calls_per_day     = 10
  backend_host      = "synthetic.openai.azure.com"
}

run "AIG_STD_001_existing_parent" {
  command = plan
  assert {
    condition     = azurerm_api_management_api_policy.this.api_management_name == "apim-lab" && azurerm_api_management_api_policy.this.resource_group_name == "rg-lab" && azurerm_api_management_api_policy.this.api_name == "lab-chat"
    error_message = "Bind to the supplied child API only."
  }
}

run "AIG_STD_001_reject_wrong_provider_subscription" {
  command = plan
  variables {
    api_management_id = "/subscriptions/00000000-0000-0000-0000-000000000009/resourceGroups/rg-lab/providers/Microsoft.ApiManagement/service/apim-lab"
  }
  expect_failures = [azurerm_api_management_api_policy.this]
}

run "AIG_STD_002_one_caller" {
  command = plan
  assert {
    condition     = strcontains(azurerm_api_management_api_policy.this.xml_content, "tenant-id=\"00000000-0000-0000-0000-000000000001\"") && strcontains(azurerm_api_management_api_policy.this.xml_content, "<application-id>00000000-0000-0000-0000-000000000002</application-id>") && strcontains(azurerm_api_management_api_policy.this.xml_content, "<audience>00000000-0000-0000-0000-000000000003</audience>") && strcontains(azurerm_api_management_api_policy.this.xml_content, "AI.Invoke") && strcontains(azurerm_api_management_api_policy.this.xml_content, "<value>app</value>")
    error_message = "Reject other tenants, clients and audiences."
  }
}

run "AIG_STD_003_backend_identity" {
  command = plan
  assert {
    condition     = strcontains(azurerm_api_management_api_policy.this.xml_content, "authentication-managed-identity resource=\"https://cognitiveservices.azure.com\" ignore-error=\"false\"") && strcontains(azurerm_api_management_api_policy.this.xml_content, "name=\"api-key\" exists-action=\"delete\"")
    error_message = "Use the managed identity and remove caller keys."
  }
}

run "AIG_STD_004_no_body_capture" {
  command = plan
  assert {
    condition     = strcontains(azurerm_api_management_api_policy.this.xml_content, "https://synthetic.openai.azure.com") && strcontains(azurerm_api_management_api_policy.this.xml_content, "copy-unmatched-params=\"false\"") && !strcontains(azurerm_api_management_api_policy.this.xml_content, ".Body")
    error_message = "Pin HTTPS and prevent body capture and query forwarding."
  }
}

run "AIG_STD_005_single_route" {
  command = plan
  assert {
    condition     = strcontains(azurerm_api_management_api_policy.this.xml_content, "/openai/deployments/lab-model/chat/completions?api-version=2024-10-21") && !strcontains(azurerm_api_management_api_policy.this.xml_content, "<retry")
    error_message = "Do not substitute or retry deployments."
  }
}

run "AIG_STD_007_usage" {
  command = plan
  assert {
    condition     = strcontains(azurerm_api_management_api_policy.this.xml_content, "name=\"AdmittedRequests\"") && strcontains(azurerm_api_management_api_policy.this.xml_content, "<dimension name=\"API ID\"")
    error_message = "Emit only the approved usage dimension."
  }
}

run "AIG_STD_008_inherit_every_section" {
  command = plan
  assert {
    condition     = length(regexall("<base />", azurerm_api_management_api_policy.this.xml_content)) == 4
    error_message = "Inherit all four sections."
  }
}

run "AIG_STD_011_minimum_limit" {
  command = plan
  variables {
    calls_per_day = 1
  }
  assert {
    condition     = strcontains(azurerm_api_management_api_policy.this.xml_content, "rate-limit-by-key calls=\"1\"") && strcontains(azurerm_api_management_api_policy.this.xml_content, "quota-by-key calls=\"1\"") && strcontains(azurerm_api_management_api_policy.this.xml_content, "ai-lab-chat-00000000-0000-0000-0000-000000000002-quota")
    error_message = "Enforce one request per window for this client."
  }
}

run "AIG_STD_008_reject_authority" {
  command = plan
  variables {
    backend_host = "synthetic.openai.azure.com.invalid"
  }
  expect_failures = [var.backend_host]
}

run "AIG_STD_008_reject_xml" {
  command = plan
  variables {
    deployment_name = "ab\" />"
  }
  expect_failures = [var.deployment_name]
}

run "AIG_STD_008_reject_tenant" {
  command = plan
  variables {
    tenant_id = "common"
  }
  expect_failures = [var.tenant_id]
}

run "AIG_STD_008_reject_parent" {
  command = plan
  variables {
    api_management_id = "/providers/other"
  }
  expect_failures = [var.api_management_id]
}

run "AIG_STD_008_reject_preview" {
  command = plan
  variables {
    api_version = "2025-01-01-preview"
  }
  expect_failures = [var.api_version]
}

run "AIG_STD_008_reject_date" {
  command = plan
  variables {
    api_version = "2025-02-30"
  }
  expect_failures = [var.api_version]
}

run "AIG_STD_011_reject_rate" {
  command = plan
  variables {
    calls_per_minute = 0
  }
  expect_failures = [var.calls_per_minute]
}

run "AIG_STD_011_reject_quota" {
  command = plan
  variables {
    calls_per_day = 0
  }
  expect_failures = [var.calls_per_day]
}

run "AIG_STD_011_reject_fraction" {
  command = plan
  variables {
    calls_per_day = 1.1
  }
  expect_failures = [var.calls_per_day]
}
