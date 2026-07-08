"""
Async APP Client
"""

from typing import Literal
from niquests import AsyncSession
from ansible_aap_api_client.common_client_needs import _CommonClientNeeds
from ansible_aap_api_client.schemas import (
    InventoryGroupRequestSchema,
    InventoryHostRequestSchema,
    InventoryRequestSchema,
    OrganizationRequestSchema,
)
from ansible_aap_api_client.enumerations import OrganizationDataEnum


class AsyncAAPClient(_CommonClientNeeds):
    """Asynchronous APP Client

    :param str base_url: Base URL for APP Client example: https://example.com
    :param str username: APP Username
    :param str password: APP Password
    :param ssl_verify: Verify SSL certificates True, False or pass the path to the certificate file
    """

    def __init__(self, base_url: str, username: str, password: str, ssl_verify: bool | str = True) -> None:
        self.is_string(value=base_url)
        self.is_string(value=username)
        self.is_string(value=password)

        if isinstance(ssl_verify, bool):
            self._ssl_verify = ssl_verify

        elif isinstance(ssl_verify, str):
            self._ssl_verify = ssl_verify

        else:
            raise TypeError(f"ssl_verify '{ssl_verify}' must be a string or boolean")

        if self.get_url_scheme(url=base_url) not in ("http", "https"):
            raise ValueError(f"invalid URL scheme: {base_url}")

        self._api_version = "/api/v2"
        self._base_url = self.url_join(base_url, self._api_version)
        self._headers = {"Content-Type": "application/json"}
        self._session = AsyncSession()
        self._session.auth = (username, password)
        self._session.headers = self._headers
        self._session.verify = ssl_verify

    async def get_all_groups(self) -> dict:
        """Get all groups

        :returns: Response
        """
        url = self.url_join(self._base_url, self.GROUPS_URI)

        response = await self._session.get(url=url)

        return response.json()

    async def get_group(self, name: str) -> dict:
        """Get all instances of a group by name

        :param name: The name of the group

        :returns: Response

        :raises TypeError: If name is not of type str
        """
        self.is_string(value=name)

        url = self.url_join(self._base_url, self.GROUPS_URI)

        response = await self._session.get(url=url, params={"name": name})

        return response.json()

    async def get_group_id(self, name: str) -> int:
        """Get the id of a group if one exists

        :param name: The name of the group

        :returns: The id of the group

        :raises ValueError: If zero or more than one instance is found
        :raises TypeError: If name is not of type str
        """
        self.is_string(value=name)

        response = await self.get_group(name=name)

        results = response["results"]

        if len(results) != 1:
            raise ValueError(f"found {len(results)} groups with name {name}")

        return results[0]["id"]

    async def delete_group(self, group_id: int) -> int | None:
        """Delete group

        :param group_id: The group id

        :returns: Response Status Code

        :raises TypeError: If inventory_id is not of type int
        """
        self.is_integer(value=group_id)

        url = self.url_join(self._base_url, self.GROUPS_URI, group_id)

        response = await self._session.delete(url=url)

        return response.status_code

    async def update_group(self, group_id: int, group: InventoryGroupRequestSchema) -> dict:
        """Update group

        :param group_id: The group id
        :param group: The group data

        :returns: Response

        :raises TypeError: If group is not a InventoryGroupRequestSchema
        :raises TypeError: If group_id is not of type int
        """
        self.is_integer(value=group_id)

        if not isinstance(group, InventoryGroupRequestSchema):
            raise TypeError(f"group must be of type InventoryGroupRequestSchema, but received {type(group)}")

        url = self.url_join(self._base_url, self.GROUPS_URI, group_id)

        response = await self._session.patch(url=url, json=group.dict())

        return response.json()

    async def add_host_to_group(self, group_id: int, host: InventoryHostRequestSchema) -> dict:
        """Add host to group

        :param group_id: The group id
        :param host: The host to add

        :returns: Response

        :raises TypeError: If host is not of type InventoryHostRequestSchema
        :raises TypeError: If group_id is not of type int
        """
        self.is_integer(value=group_id)

        if not isinstance(host, InventoryHostRequestSchema):
            raise TypeError(f"host must be of type InventoryHostRequestSchema, but received {type(host)}")

        url = self.url_join(self._base_url, self.GROUPS_URI, group_id, "hosts")

        response = await self._session.post(url=url, json=host.dict())

        return response.json()

    async def get_all_hosts(self) -> dict:
        """Get all hosts

        :returns: Response
        """
        url = self.url_join(self._base_url, self.HOSTS_URI)

        response = await self._session.get(url=url)
        return response.json()

    async def get_host(self, name: str) -> dict:
        """Get all instances of a host by name

        :param name: The name of the host

        :returns: Response

        :raises TypeError: If name is not of type str
        """
        self.is_string(value=name)

        url = self.url_join(self._base_url, self.HOSTS_URI)

        response = await self._session.get(url=url, params={"name": name})

        return response.json()

    async def get_host_id(self, name: str) -> int:
        """Get the id of a host if one exists

        :param name: The name of the host

        :returns: The id of the host

        :raises ValueError: If zero or more than one instance is found
        :raises TypeError: If name is not of type str
        """
        self.is_string(value=name)

        response = await self.get_host(name=name)

        results = response["results"]

        if len(results) != 1:
            raise ValueError(f"Expected 1 result, but received {len(results)}")

        return results[0]["id"]

    async def delete_host(self, host_id: int) -> None | int:
        """Delete a host

        :param host_id: The id of the host

        :returns: The id of the deleted host

        :raises TypeError: If host_id is not of type int
        """
        self.is_integer(value=host_id)

        url = self.url_join(self._base_url, self.HOSTS_URI, host_id)

        response = await self._session.delete(url=url)

        return response.status_code

    async def update_host(self, host_id: int, host: InventoryHostRequestSchema) -> dict:
        """Update a host

        :param host_id: The id of the host
        :param host: The inventory host object

        :returns: The updated host

        :raises TypeError: If host_id is not of type int
        :raises TypeError: If host is not of type InventoryHostRequestSchema
        """
        self.is_integer(value=host_id)

        if not isinstance(host, InventoryHostRequestSchema):
            raise TypeError(f"host must be of type InventoryHostRequestSchema, but received {type(host)}")

        url = self.url_join(self._base_url, self.HOSTS_URI, host_id)

        response = await self._session.patch(url=url, json=host.dict())

        return response.json()

    async def get_all_inventories(self) -> dict:
        """Get all inventories

        :returns: Response
        """
        url = self.url_join(self._base_url, self.INVENTORIES_URI)

        response = await self._session.get(url=url)

        return response.json()

    async def get_inventory(self, name: str) -> dict:
        """Get all instances of an inventory by name

        :param name: The inventory name

        :returns: Response

        :raises TypeError: If name is not of type str
        """
        self.is_string(value=name)

        url = self.url_join(self._base_url, self.INVENTORIES_URI)

        response = await self._session.get(url=url, params={"name": name})

        return response.json()

    async def get_inventory_id(self, name: str) -> int:
        """Get the id of an inventory if one exists

        :param name: The name of the inventory

        :returns: The id of the inventory

        :raises ValueError: If zero or more than one instance is found
        :raises TypeError: If name is not of type str
        """
        self.is_string(value=name)

        response = await self.get_inventory(name=name)

        results = response["results"]

        if len(results) != 1:
            raise ValueError(f"found {len(results)} inventories with name {name}")

        return results[0]["id"]

    async def delete_inventory(self, inventory_id: int) -> None | int:
        """Delete inventory

        :param inventory_id: The inventory id

        :returns: Response Status Code

        :raises TypeError: If inventory_id is not of type int
        """
        self.is_integer(value=inventory_id)

        url = self.url_join(self._base_url, self.INVENTORIES_URI, inventory_id)

        response = await self._session.delete(url=url)

        return response.status_code

    async def update_inventory(self, inventory_id: int, inventory: InventoryRequestSchema) -> dict:
        """Update inventory

        :param inventory_id: The inventory id
        :param inventory: The inventory data

        :returns: Response

        :raises TypeError: If inventory is not a InventoryRequestSchema
        :raises TypeError: If inventory_id is not of type int
        """
        self.is_integer(value=inventory_id)

        if not isinstance(inventory, InventoryRequestSchema):
            raise TypeError(f"inventory must be of type InventoryRequestSchema, but received {type(inventory)}")

        url = self.url_join(self._base_url, self.INVENTORIES_URI, inventory_id)

        response = await self._session.patch(url=url, json=inventory.dict())

        return response.json()

    async def create_inventory(self, inventory: InventoryRequestSchema) -> dict:
        """Create inventory

        :param inventory: The inventory to create

        :returns: Response

        :raises TypeError: If inventory is not a InventoryRequestSchema
        """
        if not isinstance(inventory, InventoryRequestSchema):
            raise TypeError(f"inventory must be of type InventoryRequestSchema, but received {type(inventory)}")

        url = self.url_join(self._base_url, self.INVENTORIES_URI)

        response = await self._session.post(url=url, json=inventory.dict())

        return response.json()

    async def add_host_to_inventory(self, inventory_id: int, host: InventoryHostRequestSchema) -> dict:
        """Add host to inventory

        :param inventory_id: The inventory id
        :param host: The host to add

        :returns: Response

        :raises TypeError: If host is not an InventoryHostRequestSchema
        """
        self.is_integer(value=inventory_id)

        if not isinstance(host, InventoryHostRequestSchema):
            raise TypeError(f"host must be of type InventoryHostRequestSchema, but received {type(host)}")

        url = self.url_join(self._base_url, self.INVENTORIES_URI, inventory_id, self.HOSTS_URI)

        response = await self._session.post(url=url, json=host.dict())

        return response.json()

    async def add_group_to_inventory(self, inventory_id: int, group: InventoryGroupRequestSchema) -> dict:
        """Add group to inventory

        :param inventory_id: The inventory id
        :param group: The group to add

        :returns: Response

        :raises TypeError: If group is not an InventoryGroupRequestSchema
        """
        self.is_integer(value=inventory_id)

        if not isinstance(group, InventoryGroupRequestSchema):
            raise TypeError(f"group must be of type InventoryGroupRequestSchema, but received {type(group)}")

        url = self.url_join(self._base_url, self.INVENTORIES_URI, inventory_id, self.GROUPS_URI)

        response = await self._session.post(url=url, json=group.dict())

        return response.json()

    async def get_all_job_templates(self) -> dict:
        """Get all job templates

        :returns: Response
        """
        url = self.url_join(self._base_url, self.JOB_TEMPLATES_URI)

        response = await self._session.get(url=url)

        return response.json()

    async def get_job_template(self, name: str) -> dict:
        """Get all instances of a job template by name

        :param name: The name of the job template

        :returns: Response

        :raises TypeError: If name is not of type str
        """
        self.is_string(value=name)

        url = self.url_join(self._base_url, self.JOB_TEMPLATES_URI)

        response = await self._session.get(url=url, params={"name": name})

        return response.json()

    async def get_job_template_id(self, name: str) -> int:
        """Get the id of a job template if one exists

        :param name: The name of the job template

        :returns: The id of the job template

        :raises ValueError: If zero or more than one instance is found
        :raises TypeError: If name is not of type str
        """
        self.is_string(value=name)

        response = await self.get_job_template(name=name)

        results = response["results"]

        if len(results) != 1:
            raise ValueError(f"Expected 1 job template, but received {len(results)}")

        return results[0]["id"]

    async def launch_job_template(self, job_template_id: int, **kwargs) -> dict:
        """Launch a job template

        :param job_template_id: The id of the job template
        :param kwargs: The key word args to launch the job with, example: inventory=1, extra_vars={"key": "value"}

        :returns: Response

        :raises TypeError: If job_template_id is not of type int
        """
        self.is_integer(value=job_template_id)

        url = self.url_join(self._base_url, self.JOB_TEMPLATES_URI, job_template_id, "launch")

        response = await self._session.post(url=url, json=kwargs)

        return response.json()

    async def get_all_jobs(self) -> dict:
        """Get all jobs

        :returns: Response
        """
        url = self.url_join(self._base_url, self.JOBS_URI)

        response = await self._session.get(url=url)

        return response.json()

    async def get_job(self, job_id: int) -> dict:
        """Get a job by id

        :param job_id: The ID of the job

        :returns: Response

        :raises TypeError: If job_id is not of type int
        """
        self.is_integer(value=job_id)

        url = self.url_join(self._base_url, self.JOBS_URI, job_id)

        response = await self._session.get(url=url)

        return response.json()

    async def get_job_stdout(self, job_id: int, output_format: Literal["txt", "json", "html"] = "txt") -> None | str:
        """Get the stdout of a job by id, this is the ansible run log

        :param job_id: The ID of the job
        :param output_format: The format of the output default: txt

        :returns: The stdout of the job

        :raises TypeError: If job_id is not of type int
        """
        self.is_integer(value=job_id)

        url = self.url_join(self._base_url, self.JOBS_URI, job_id, "stdout")

        response = await self._session.get(url=url, params={"format": output_format})

        return response.text

    async def get_job_status(self, job_id: int) -> str:
        """Get the status of a job by id

        :param job_id: The ID of the job

        :returns: The status of the job

        :raises TypeError: If job_id is not of type int
        """
        self.is_integer(value=job_id)

        response = await self.get_job(job_id=job_id)

        return response["status"]

    async def get_all_organizations(self) -> dict:
        """Get all organizations

        :returns: Response
        """
        url = self.url_join(self._base_url, self.ORGANIZATIONS_URI)

        response = await self._session.get(url=url)

        return response.json()

    async def get_organization(self, name: str) -> dict:
        """Get an organization by name

        :param name: The name of the organization

        :returns: Response

        :raises TypeError: If name is not of type str
        """
        self.is_string(value=name)

        url = self.url_join(self._base_url, self.ORGANIZATIONS_URI)

        response = await self._session.get(url=url, params={"name": name})

        return response.json()

    async def get_organization_id(self, name: str) -> int:
        """Get the id of an organization if one exists

        :param name: The name of the organization

        :returns: The id of the organization

        :raises ValueError: If zero or more than one instance is found
        :raises TypeError: If name is not of type str
        """
        self.is_string(value=name)

        response = await self.get_organization(name=name)

        results = response["results"]

        if len(results) != 1:
            raise ValueError(f"found {len(results)} organizations with name {name}")

        return results[0]["id"]

    async def get_organization_data(self, name: str, data_type: OrganizationDataEnum | str) -> dict:
        """Get the data of an organization by organization name and data type

        :param name: The name of the organization
        :param data_type: The type of data to retrieve

        :returns: The data of the organization

        :raises TypeError: If name is not of type str
        :raises TypeError: If data_type is not of type OrganizationDataEnum or str
        """
        self.is_string(value=name)

        org_result = await self.get_organization(name=name)

        if isinstance(data_type, OrganizationDataEnum):
            uri = org_result["results"][0]["related"][data_type.value]

        elif isinstance(data_type, str):
            uri = org_result["results"][0]["related"][OrganizationDataEnum(data_type).value]

        else:
            raise TypeError(f"data_type must be of type OrganizationDataEnum or str, but received {type(data_type)}")

        url = self.url_join(self._base_url, uri)

        result = await self._session.get(url=url)

        return result.json()

    async def delete_organization(self, organization_id: int) -> None | int:
        """Delete organization

        :param organization_id: The id of the organization

        :returns: Response Status Code

        :raises TypeError: If organization_id is not of type int
        """
        self.is_integer(value=organization_id)

        url = self.url_join(self._base_url, self.ORGANIZATIONS_URI, organization_id)

        response = await self._session.delete(url=url)

        return response.status_code

    async def update_organization(self, organization_id: int, organization: OrganizationRequestSchema) -> dict:
        """Update a organization

        :param organization_id: The id of the OrganizationRequestSchema
        :param organization: The organization object

        :returns: The updated host

        :raises TypeError: If organization_id is not of type int
        :raises TypeError: If organization is not of type OrganizationRequestSchema
        """
        self.is_integer(value=organization_id)

        if not isinstance(organization, OrganizationRequestSchema):
            raise TypeError(
                f"organization must be of type OrganizationRequestSchema, but received {type(organization)}"
            )

        url = self.url_join(self._base_url, self.ORGANIZATIONS_URI, organization_id)

        response = await self._session.patch(url=url, json=organization.dict())

        return response.json()

    async def create_organization(self, organization: OrganizationRequestSchema) -> dict:
        """Create an organization

        :param organization: The organization object

        :returns: The created organization

        :raises TypeError: If organization is not of type OrganizationRequestSchema
        """
        if not isinstance(organization, OrganizationRequestSchema):
            raise TypeError(
                f"organization must be of type OrganizationRequestSchema, but received {type(organization)}"
            )

        url = self.url_join(self._base_url, self.ORGANIZATIONS_URI)

        response = await self._session.post(url=url, json=organization.dict())

        return response.json()

    async def get_all_projects(self) -> dict:
        """Get all projects

        :returns: The created organization
        """
        url = self.url_join(self._base_url, self.PROJECTS_URI)

        response = await self._session.get(url=url)

        return response.json()

    async def get_project(self, name: str) -> dict:
        """Get a project by name

        :param name: The name of the project

        :returns: Response

        :raises TypeError: If name is not of type str
        """
        self.is_string(value=name)

        url = self.url_join(self._base_url, self.PROJECTS_URI)

        response = await self._session.get(url=url, params={"name": name})

        return response.json()

    async def get_project_id(self, name: str) -> int:
        """Get the id of a project if one exists

        :param name: The name of the project

        :returns: The id of the project

        :raises ValueError: If zero or more than one instance is found
        :raises TypeError: If name is not of type str
        """
        self.is_string(value=name)

        response = await self.get_project(name=name)

        results = response["results"]

        if len(results) != 1:
            raise ValueError(f"found {len(results)} project with name {name}")

        return results[0]["id"]

    async def sync_project(self, name: str) -> dict:
        """Sync a project by name

        :param name: The name of the project

        :returns: Response

        :raises TypeError: If name is not of type str
        :raises ValueError: If zero instances is found
        """
        self.is_string(value=name)

        response = await self.get_project(name=name)

        if response["count"] == 0:
            raise ValueError(f"found {response['count']} projects with name {name}")

        uri = response["results"][0]["related"]["update"]

        url = self.url_join(self._base_url, uri)

        response = await self._session.post(url=url)

        return response.json()
