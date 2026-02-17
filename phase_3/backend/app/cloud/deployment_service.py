import os
import json
import yaml
import logging
from typing import Dict, List, Any, Optional
from datetime import datetime
import asyncio
from pathlib import Path

try:
    import boto3
    from botocore.exceptions import ClientError
    AWS_AVAILABLE = True
except ImportError:
    AWS_AVAILABLE = False
    logging.warning("AWS SDK not available, cloud deployment features limited")

try:
    from kubernetes import client, config
    K8S_AVAILABLE = True
except ImportError:
    K8S_AVAILABLE = False
    logging.warning("Kubernetes client not available, K8s deployment features limited")

class CloudDeploymentService:
    """Cloud deployment and scaling service"""
    
    def __init__(self, deployment_config: Optional[Dict[str, Any]] = None):
        self.logger = logging.getLogger("CloudDeploymentService")
        self.deployment_config = deployment_config or {}
        self._initialized = False
        
        # Cloud providers
        self.aws_session = None
        self.k8s_client = None
        
        # Deployment settings
        self.default_config = {
            "provider": "aws",
            "region": "us-east-1",
            "environment": "production",
            "auto_scaling": {
                "enabled": True,
                "min_instances": 2,
                "max_instances": 10,
                "target_cpu": 70,
                "target_memory": 80
            },
            "monitoring": {
                "enabled": True,
                "metrics": ["cpu", "memory", "requests", "errors"],
                "alerting": True
            },
            "security": {
                "ssl_enabled": True,
                "firewall_enabled": True,
                "access_logging": True
            }
        }
        
        # Merge with provided config
        self.config = {**self.default_config, **self.deployment_config}
    
    async def initialize(self) -> None:
        """Initialize cloud deployment service"""
        try:
            self.logger.info("Initializing cloud deployment service...")
            
            # Initialize based on provider
            if self.config["provider"] == "aws" and AWS_AVAILABLE:
                await self._initialize_aws()
            elif self.config["provider"] == "kubernetes" and K8S_AVAILABLE:
                await self._initialize_kubernetes()
            
            self._initialized = True
            self.logger.info("Cloud deployment service initialized successfully")
            
        except Exception as e:
            self.logger.error(f"Failed to initialize cloud deployment service: {e}")
            raise
    
    async def _initialize_aws(self) -> None:
        """Initialize AWS services"""
        try:
            # Create AWS session
            self.aws_session = boto3.Session(
                region_name=self.config["region"],
                aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID"),
                aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY")
            )
            
            # Test AWS connection
            sts_client = self.aws_session.client('sts')
            identity = sts_client.get_caller_identity()
            self.logger.info(f"AWS initialized with identity: {identity.get('Arn')}")
            
        except Exception as e:
            self.logger.error(f"Failed to initialize AWS: {e}")
            raise
    
    async def _initialize_kubernetes(self) -> None:
        """Initialize Kubernetes client"""
        try:
            # Load kube config
            config.load_kube_config()
            
            # Initialize API clients
            self.k8s_client = client.CoreV1Api()
            self.apps_client = client.AppsV1Api()
            
            # Test K8s connection
            version = client.VersionApi().get_code()
            self.logger.info(f"Kubernetes initialized with version: {version.git_version}")
            
        except Exception as e:
            self.logger.error(f"Failed to initialize Kubernetes: {e}")
            raise
    
    async def deploy_application(self, app_config: Dict[str, Any]) -> Dict[str, Any]:
        """Deploy application to cloud"""
        if not self._initialized:
            await self.initialize()
        
        try:
            deployment_id = f"deployment-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
            
            if self.config["provider"] == "aws":
                return await self._deploy_to_aws(app_config, deployment_id)
            elif self.config["provider"] == "kubernetes":
                return await self._deploy_to_kubernetes(app_config, deployment_id)
            else:
                raise ValueError(f"Unsupported provider: {self.config['provider']}")
                
        except Exception as e:
            self.logger.error(f"Deployment failed: {e}")
            return {
                "success": False,
                "error": str(e),
                "deployment_id": deployment_id,
                "timestamp": datetime.now().isoformat()
            }
    
    async def _deploy_to_aws(self, app_config: Dict[str, Any], deployment_id: str) -> Dict[str, Any]:
        """Deploy to AWS using ECS/EKS"""
        try:
            # Create ECS cluster
            ecs_client = self.aws_session.client('ecs')
            
            cluster_name = f"wandering-wheels-{self.config['environment']}"
            
            # Create cluster if it doesn't exist
            try:
                response = ecs_client.create_cluster(
                    clusterName=cluster_name,
                    capacityProviders=['FARGATE', 'FARGATE_SPOT']
                )
                self.logger.info(f"Created ECS cluster: {cluster_name}")
            except ecs_client.exceptions.ClientError as e:
                if "Cluster already exists" not in str(e):
                    raise
            
            # Create task definition
            task_definition = {
                "family": f"wandering-wheels-{deployment_id}",
                "networkMode": "awsvpc",
                "requiresCompatibilities": ["FARGATE"],
                "cpu": app_config.get("cpu", "256"),
                "memory": app_config.get("memory", "512"),
                "executionRoleArn": self._get_execution_role_arn(),
                "containerDefinitions": [
                    {
                        "name": app_config["name"],
                        "image": app_config["image"],
                        "portMappings": [
                            {
                                "containerPort": app_config.get("port", 8080),
                                "protocol": "tcp"
                            }
                        ],
                        "environment": [
                            {"name": key, "value": str(value)}
                            for key, value in app_config.get("environment", {}).items()
                        ],
                        "logConfiguration": {
                            "logDriver": "awslogs",
                            "options": {
                                "awslogs-group": f"/ecs/{cluster_name}",
                                "awslogs-region": self.config["region"],
                                "awslogs-stream-prefix": "ecs"
                            }
                        }
                    }
                ]
            }
            
            # Register task definition
            task_response = ecs_client.register_task_definition(**task_definition)
            task_arn = task_response["taskDefinition"]["taskDefinitionArn"]
            
            # Create service
            service_name = f"wandering-wheels-service-{deployment_id}"
            
            service_response = ecs_client.create_service(
                cluster=cluster_name,
                serviceName=service_name,
                taskDefinition=task_arn,
                desiredCount=app_config.get("instances", 2),
                launchType="FARGATE",
                networkConfiguration={
                    "awsvpcConfiguration": {
                        "subnets": app_config.get("subnets", []),
                        "securityGroups": app_config.get("security_groups", []),
                        "assignPublicIp": "ENABLED"
                    }
                },
                loadBalancers=app_config.get("load_balancers", [])
            )
            
            # Set up auto scaling if enabled
            if self.config["auto_scaling"]["enabled"]:
                await self._setup_auto_scaling(cluster_name, service_name, app_config)
            
            return {
                "success": True,
                "deployment_id": deployment_id,
                "cluster_name": cluster_name,
                "service_name": service_name,
                "task_arn": task_arn,
                "provider": "aws",
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"AWS deployment failed: {e}")
            raise
    
    async def _deploy_to_kubernetes(self, app_config: Dict[str, Any], deployment_id: str) -> Dict[str, Any]:
        """Deploy to Kubernetes"""
        try:
            # Create namespace
            namespace = f"wandering-wheels-{self.config['environment']}"
            
            namespace_obj = client.V1Namespace(
                metadata=client.V1ObjectMeta(name=namespace)
            )
            
            try:
                self.k8s_client.create_namespace(namespace_obj)
            except client.exceptions.ApiException as e:
                if e.status != 409:  # Conflict - namespace already exists
                    raise
            
            # Create deployment
            deployment = client.V1Deployment(
                metadata=client.V1ObjectMeta(
                    name=f"wandering-wheels-{deployment_id}",
                    namespace=namespace,
                    labels={"app": "wandering-wheels", "deployment": deployment_id}
                ),
                spec=client.V1DeploymentSpec(
                    replicas=app_config.get("instances", 2),
                    selector=client.V1LabelSelector(
                        match_labels={"app": "wandering-wheels"}
                    ),
                    template=client.V1PodTemplateSpec(
                        metadata=client.V1ObjectMeta(
                            labels={"app": "wandering-wheels", "deployment": deployment_id}
                        ),
                        spec=client.V1PodSpec(
                            containers=[
                                client.V1Container(
                                    name=app_config["name"],
                                    image=app_config["image"],
                                    ports=[client.V1ContainerPort(
                                        container_port=app_config.get("port", 8080)
                                    )],
                                    env=[
                                        client.V1EnvVar(name=key, value=str(value))
                                        for key, value in app_config.get("environment", {}).items()
                                    ],
                                    resources=client.V1ResourceRequirements(
                                        requests={
                                            "cpu": app_config.get("cpu", "250m"),
                                            "memory": app_config.get("memory", "512Mi")
                                        },
                                        limits={
                                            "cpu": app_config.get("cpu_limit", "500m"),
                                            "memory": app_config.get("memory_limit", "1Gi")
                                        }
                                    )
                                )
                            ]
                        )
                    )
                )
            )
            
            # Create deployment
            self.apps_client.create_namespaced_deployment(namespace, deployment)
            
            # Create service
            service = client.V1Service(
                metadata=client.V1ObjectMeta(
                    name=f"wandering-wheels-service-{deployment_id}",
                    namespace=namespace
                ),
                spec=client.V1ServiceSpec(
                    selector={"app": "wandering-wheels"},
                    ports=[client.V1ServicePort(
                        port=80,
                        target_port=app_config.get("port", 8080)
                    )],
                    type="LoadBalancer"
                )
            )
            
            self.k8s_client.create_namespaced_service(namespace, service)
            
            # Set up auto scaling if enabled
            if self.config["auto_scaling"]["enabled"]:
                await self._setup_kubernetes_auto_scaling(namespace, deployment_id, app_config)
            
            return {
                "success": True,
                "deployment_id": deployment_id,
                "namespace": namespace,
                "deployment_name": f"wandering-wheels-{deployment_id}",
                "service_name": f"wandering-wheels-service-{deployment_id}",
                "provider": "kubernetes",
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Kubernetes deployment failed: {e}")
            raise
    
    async def _setup_auto_scaling(self, cluster_name: str, service_name: str, app_config: Dict[str, Any]) -> None:
        """Set up auto scaling for AWS ECS"""
        try:
            autoscaling_client = self.aws_session.client('application-autoscaling')
            
            # Register scalable target
            scalable_target = autoscaling_client.register_scalable_target(
                ServiceNamespace="ecs",
                ResourceId=f"service/{cluster_name}/{service_name}",
                ScalableDimension="ecs:service:DesiredCount",
                MinCapacity=self.config["auto_scaling"]["min_instances"],
                MaxCapacity=self.config["auto_scaling"]["max_instances"]
            )
            
            # Create scaling policies
            # CPU-based scaling
            autoscaling_client.put_scaling_policy(
                PolicyName=f"{service_name}-cpu-scaling",
                ServiceNamespace="ecs",
                ResourceId=f"service/{cluster_name}/{service_name}",
                ScalableDimension="ecs:service:DesiredCount",
                PolicyType="TargetTrackingScaling",
                TargetTrackingScalingPolicyConfiguration={
                    "TargetValue": self.config["auto_scaling"]["target_cpu"],
                    "PredefinedMetricSpecification": {
                        "PredefinedMetricType": "ECSServiceAverageCPUUtilization"
                    }
                }
            )
            
            # Memory-based scaling
            autoscaling_client.put_scaling_policy(
                PolicyName=f"{service_name}-memory-scaling",
                ServiceNamespace="ecs",
                ResourceId=f"service/{cluster_name}/{service_name}",
                ScalableDimension="ecs:service:DesiredCount",
                PolicyType="TargetTrackingScaling",
                TargetTrackingScalingPolicyConfiguration={
                    "TargetValue": self.config["auto_scaling"]["target_memory"],
                    "PredefinedMetricSpecification": {
                        "PredefinedMetricType": "ECSServiceAverageMemoryUtilization"
                    }
                }
            )
            
            self.logger.info(f"Auto scaling configured for service: {service_name}")
            
        except Exception as e:
            self.logger.error(f"Failed to set up auto scaling: {e}")
    
    async def _setup_kubernetes_auto_scaling(self, namespace: str, deployment_id: str, app_config: Dict[str, Any]) -> None:
        """Set up auto scaling for Kubernetes"""
        try:
            # This would require the Kubernetes autoscaling API
            # For now, just log that auto scaling would be set up
            self.logger.info(f"Kubernetes auto scaling would be set up for deployment: {deployment_id}")
            
        except Exception as e:
            self.logger.error(f"Failed to set up Kubernetes auto scaling: {e}")
    
    def _get_execution_role_arn(self) -> str:
        """Get ECS task execution role ARN"""
        # This should be configured based on your AWS setup
        return os.getenv("ECS_EXECUTION_ROLE_ARN", "arn:aws:iam::123456789012:role/ecsTaskExecutionRole")
    
    async def scale_application(self, deployment_id: str, desired_instances: int) -> Dict[str, Any]:
        """Scale application to desired number of instances"""
        try:
            if self.config["provider"] == "aws":
                return await self._scale_aws_application(deployment_id, desired_instances)
            elif self.config["provider"] == "kubernetes":
                return await self._scale_kubernetes_application(deployment_id, desired_instances)
            else:
                raise ValueError(f"Unsupported provider: {self.config['provider']}")
                
        except Exception as e:
            self.logger.error(f"Scaling failed: {e}")
            return {
                "success": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    async def _scale_aws_application(self, deployment_id: str, desired_instances: int) -> Dict[str, Any]:
        """Scale AWS ECS service"""
        try:
            ecs_client = self.aws_session.client('ecs')
            cluster_name = f"wandering-wheels-{self.config['environment']}"
            service_name = f"wandering-wheels-service-{deployment_id}"
            
            # Update service
            response = ecs_client.update_service(
                cluster=cluster_name,
                service=service_name,
                desiredCount=desired_instances
            )
            
            return {
                "success": True,
                "deployment_id": deployment_id,
                "desired_instances": desired_instances,
                "current_instances": response["service"]["desiredCount"],
                "provider": "aws",
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"AWS scaling failed: {e}")
            raise
    
    async def _scale_kubernetes_application(self, deployment_id: str, desired_instances: int) -> Dict[str, Any]:
        """Scale Kubernetes deployment"""
        try:
            namespace = f"wandering-wheels-{self.config['environment']}"
            deployment_name = f"wandering-wheels-{deployment_id}"
            
            # Update deployment
            self.apps_client.patch_namespaced_deployment_scale(
                name=deployment_name,
                namespace=namespace,
                body={"spec": {"replicas": desired_instances}}
            )
            
            return {
                "success": True,
                "deployment_id": deployment_id,
                "desired_instances": desired_instances,
                "provider": "kubernetes",
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Kubernetes scaling failed: {e}")
            raise
    
    async def get_deployment_status(self, deployment_id: str) -> Dict[str, Any]:
        """Get deployment status"""
        try:
            if self.config["provider"] == "aws":
                return await self._get_aws_deployment_status(deployment_id)
            elif self.config["provider"] == "kubernetes":
                return await self._get_kubernetes_deployment_status(deployment_id)
            else:
                raise ValueError(f"Unsupported provider: {self.config['provider']}")
                
        except Exception as e:
            self.logger.error(f"Failed to get deployment status: {e}")
            return {
                "success": False,
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
    
    async def _get_aws_deployment_status(self, deployment_id: str) -> Dict[str, Any]:
        """Get AWS deployment status"""
        try:
            ecs_client = self.aws_session.client('ecs')
            cloudwatch_client = self.aws_session.client('cloudwatch')
            
            cluster_name = f"wandering-wheels-{self.config['environment']}"
            service_name = f"wandering-wheels-service-{deployment_id}"
            
            # Get service status
            service_response = ecs_client.describe_services(
                cluster=cluster_name,
                services=[service_name]
            )
            
            service = service_response["services"][0]
            
            # Get CloudWatch metrics
            metrics = {}
            try:
                cpu_metric = cloudwatch_client.get_metric_statistics(
                    Namespace="AWS/ECS",
                    MetricName="CPUUtilization",
                    Dimensions=[
                        {"Name": "ServiceName", "Value": service_name},
                        {"Name": "ClusterName", "Value": cluster_name}
                    ],
                    StartTime=datetime.utcnow() - timedelta(hours=1),
                    EndTime=datetime.utcnow(),
                    Period=300,
                    Statistics=["Average"]
                )
                
                if cpu_metric["Datapoints"]:
                    metrics["cpu_utilization"] = cpu_metric["Datapoints"][-1]["Average"]
                    
            except Exception as e:
                self.logger.warning(f"Failed to get CloudWatch metrics: {e}")
            
            return {
                "success": True,
                "deployment_id": deployment_id,
                "status": service["status"],
                "running_count": service["runningCount"],
                "desired_count": service["desiredCount"],
                "pending_count": service["pendingCount"],
                "task_definition": service["taskDefinition"],
                "deployments": service["deployments"],
                "metrics": metrics,
                "provider": "aws",
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Failed to get AWS deployment status: {e}")
            raise
    
    async def _get_kubernetes_deployment_status(self, deployment_id: str) -> Dict[str, Any]:
        """Get Kubernetes deployment status"""
        try:
            namespace = f"wandering-wheels-{self.config['environment']}"
            deployment_name = f"wandering-wheels-{deployment_id}"
            
            # Get deployment status
            deployment = self.apps_client.read_namespaced_deployment(
                name=deployment_name,
                namespace=namespace
            )
            
            # Get pods
            pods = self.k8s_client.list_namespaced_pod(
                namespace=namespace,
                label_selector=f"deployment={deployment_id}"
            )
            
            # Count pod statuses
            pod_statuses = {}
            for pod in pods.items:
                status = pod.status.phase
                pod_statuses[status] = pod_statuses.get(status, 0) + 1
            
            return {
                "success": True,
                "deployment_id": deployment_id,
                "status": deployment.status.conditions[-1].type if deployment.status.conditions else "Unknown",
                "replicas": deployment.spec.replicas,
                "ready_replicas": deployment.status.ready_replicas,
                "available_replicas": deployment.status.available_replicas,
                "pod_statuses": pod_statuses,
                "provider": "kubernetes",
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Failed to get Kubernetes deployment status: {e}")
            raise
    
    async def health_check(self) -> Dict[str, Any]:
        """Check health of cloud deployment service"""
        return {
            "status": "healthy" if self._initialized else "uninitialized",
            "provider": self.config["provider"],
            "aws_available": AWS_AVAILABLE,
            "kubernetes_available": K8S_AVAILABLE,
            "auto_scaling_enabled": self.config["auto_scaling"]["enabled"],
            "monitoring_enabled": self.config["monitoring"]["enabled"],
            "timestamp": datetime.now().isoformat()
        }
