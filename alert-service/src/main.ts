import 'reflect-metadata';
import { Controller, Get, Injectable, Module, OnModuleInit } from '@nestjs/common';
import { NestFactory } from '@nestjs/core';
import { Kafka } from 'kafkajs';

interface Alert { camera: string; count: number; time: number }

@Injectable()
class AlertService implements OnModuleInit {
  private alerts: Alert[] = [];

  async onModuleInit() {
    const kafka = new Kafka({ brokers: [process.env.KAFKA_BROKER ?? 'localhost:9092'] });
    const consumer = kafka.consumer({ groupId: 'alert-service' });
    await consumer.connect();
    await consumer.subscribe({ topic: 'violations', fromBeginning: true });
    await consumer.run({
      eachMessage: async ({ message }) => {
        this.alerts.unshift(JSON.parse(message.value!.toString()));
        this.alerts.length = Math.min(this.alerts.length, 50);
      },
    });
  }

  latest() { return this.alerts; }
}

@Controller('alerts')
class AlertController {
  constructor(private readonly service: AlertService) {}
  @Get() list() { return this.service.latest(); }
}

@Module({ controllers: [AlertController], providers: [AlertService] })
class AppModule {}

async function bootstrap() {
  const app = await NestFactory.create(AppModule);
  app.enableCors();
  await app.listen(3000);
}
bootstrap().catch((e) => { console.error(e); process.exit(1); });
