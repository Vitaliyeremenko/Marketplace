import { Injectable, Logger } from '@nestjs/common';
import * as nodemailer from 'nodemailer';
import { Transporter } from 'nodemailer';

export interface SendEmailInput {
  to?: string;
  subject: string;
  text: string;
}

@Injectable()
export class EmailService {
  private readonly logger = new Logger(EmailService.name);
  private readonly transporter: Transporter;
  private readonly from =
    process.env.NOTIFICATION_FROM_EMAIL ?? 'no-reply@orderplatform.local';
  private readonly defaultTo =
    process.env.DEFAULT_NOTIFICATION_EMAIL ?? 'customer@example.com';

  constructor() {
    this.transporter = nodemailer.createTransport({
      host: process.env.SMTP_HOST ?? 'localhost',
      port: Number(process.env.SMTP_PORT ?? 1025),
      secure: false
    });
  }

  async send(input: SendEmailInput): Promise<void> {
    const to = input.to ?? this.defaultTo;

    await this.transporter.sendMail({
      from: this.from,
      to,
      subject: input.subject,
      text: input.text
    });

    this.logger.log(`Sent email to ${to}: ${input.subject}`);
  }
}
